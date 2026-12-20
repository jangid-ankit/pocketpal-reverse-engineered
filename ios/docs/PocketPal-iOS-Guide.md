# PocketPal on iPhone

A concise guide to the repository, local GGUF inference, and iOS development.
Markdown companion to [the PDF guide](PocketPal-iOS-Guide.pdf).

## Context for readers and AI agents

- **Scope:** main-app text chat on iOS, with notes on vision, voice and Shortcuts.
- **Snapshot:** checkout `d09af07c` plus existing local iOS changes, inspected **2026-12-20**.
- **Versions:** PocketPal `1.25.1`, React Native `0.87.1`, llama.rn `0.13.0-rc.11`.
- **Local setup:** physical iPhone 16, bundle ID `com.ankit.pocketpal`, free Apple Developer Personal Team, Hermes enabled.
- All repository paths below are relative to the **repository root**, not `ios/`.
- This is descriptive context, not a replacement for `AGENTS.md`. Recheck the current code before making changes; local build settings may differ from upstream.
- **Evidence boundary:** Release build, install, launch and database startup were verified. Offline generation and actual GPU inference were **not** verified. See section 10.

## 1. An LLM inside your iPhone

PocketPal supplies the interface. llama.cpp runs the model locally.

```mermaid
flowchart TD
    UI["React Native + Hermes: screens, state, chat orchestration"]
    JSI["llama.rn + JSI: JavaScript calls native C++"]
    CORE["llama.cpp + ggml: load weights and generate tokens"]
    HW["iPhone CPU + Metal GPU: local computation"]
    UI --> JSI --> CORE --> HW
```

| Layer | Responsibility |
|---|---|
| React Native + Hermes | Screens, state and chat orchestration. Hermes executes the app's JavaScript. |
| llama.rn + JSI | JSI means JavaScript Interface. It connects JavaScript and C++; native tasks run model work and return results. |
| llama.cpp + ggml | llama.cpp loads weights and generates tokens. ggml supplies the tensor operations used to evaluate the model. |
| CPU + Metal GPU | Compute runs on the phone. Metal accelerates supported operations on the GPU. |

**Two different files:** `main.jsbundle` contains app code; a `.gguf` contains model data. A standalone app needs the first. Local chat also needs the second.

Sources: A, B, C, H in section 10.

## 2. Repository map

Most application behavior lives in TypeScript. Xcode shows the native iOS part.

| Location | Responsibility |
|---|---|
| `index.js` → `App.tsx` | Registers PocketPal, mounts providers and navigation. |
| `src/screens/`, `src/components/` | Screens and reusable UI. Start with ModelsScreen and ChatView. |
| `src/hooks/useChatSession.ts` | Assembles a chat request and consumes streamed agent events. |
| `src/store/` | MobX state. ModelStore owns model loading and the active engine; ChatSessionStore owns chat state. |
| `src/services/agent/` | AgentRunner coordinates generation and optional tool calls. |
| `src/api/completionEngines.ts` | One completion interface with separate local and remote implementations. |
| `src/database/`, `src/repositories/` | WatermelonDB schema, migrations and durable chat writes. |
| `ios/` | App launch, native wrappers, signing, CocoaPods and Xcode schemes. |
| `patches/`, `scripts/` | Dependency fixes and build helpers. Postinstall applies patches; preserve them. |

**Suggested reading order:** ModelsScreen → ModelStore → useChatSession → AgentRunner → LocalCompletionEngine → llama.rn.

Sources: A, B, D, E, F, G.

## 3. From GGUF file to loaded model

Downloading stores bytes on disk. Loading creates a live inference context.

A GGUF contains tensor weights and metadata, usually including tokenizer data and a chat template. The runtime must support the model's architecture.

```mermaid
flowchart TD
    FILES["Import from Files"] --> COPY["Copy into Documents/models/local/"]
    DOWNLOAD["Download in app"] --> DM["DownloadManager writes model file"]
    COPY --> CHECK["Resolve path and metadata; check memory and optional requirements"]
    DM --> CHECK
    CHECK --> QUEUE["Serialize context switch; release old model"]
    QUEUE --> INIT["initLlama: model path + effective settings"]
    INIT --> READY["LlamaContext + LocalCompletionEngine ready"]
```

1. **Resolve and check:** ModelStore resolves the path and metadata, then checks memory and optional vision/draft requirements.
2. **Serialize the switch:** a context-operation queue releases the old model before loading another. Newer load requests supersede stale ones.
3. **Create the context:** `initLlama({model: path, ...settings})` calls native loading. CPU/GPU choices, context size and cache settings apply here.
4. **Ready to generate:** configure stop tokens and model capabilities; store the `LlamaContext` and wrap it in `LocalCompletionEngine`.

**GGUF is a format, not a compatibility guarantee.** A file can be too large, incomplete, or use an unsupported architecture.

Sources: B, C, E, H.

## 4. One chat turn

A token is a text piece, not always a whole word. Replies arrive as streamed chunks.

```mermaid
flowchart TD
    LEASE["Acquire exclusive generation lease"]
    PREP["Save input; assemble system prompt, history and settings"]
    AGENT["AgentRunner calls LocalCompletionEngine"]
    FORMAT["llama.rn applies chat template and stop markers"]
    EVAL["Tokenize and evaluate prompt"]
    SAMPLE["Sample next token"]
    STREAM["Native callback: text, reasoning or tool-call data"]
    STOP{"End token, stop rule, limit or cancellation?"}
    SAVE["Finalize stored chat steps"]
    LEASE --> PREP --> AGENT --> FORMAT --> EVAL --> SAMPLE --> STREAM --> STOP
    STOP -->|No| NEXT["Evaluate next token"] --> SAMPLE
    STOP -->|Yes| SAVE
```

- **Own the engine:** a generation lease gives this run exclusive use of its engine. Model changes and Stop can abort it.
- **Prepare:** a Pal is a saved assistant setup. Combine its system prompt, chat history, new input and generation settings.
- **Format:** the chat template turns role-labelled messages into the model's prompt syntax and stop markers.
- **Evaluate and sample:** llama.cpp evaluates the prompt, then repeatedly samples a next token. Temperature controls randomness; `n_predict` caps output tokens.
- **Stream and save:** native callbacks return text, reasoning or tool-call data. The hook updates visible state and finalizes stored chat steps.

With tools enabled, AgentRunner can feed a tool result into a follow-up generation. The diagram shows the core generation path; that optional tool loop sits around it.

Sources: B, C, D.

## 5. Memory and Metal

The GGUF file size is only one part of working memory:

```text
Working memory includes:
  model weights + KV cache + working buffers + the app itself
```

The KV cache reuses attention state from processed tokens, avoiding repeated work.

| Setting / concept | Meaning |
|---|---|
| Quantization | Stores weights with fewer bits. Often reduces file size and memory, with a quality tradeoff. The exact quantization matters. |
| `n_ctx` | Token capacity for the active context. Larger contexts generally need more KV-cache memory. This is not the number of saved chats. |
| `n_gpu_layers` | Requests GPU offload. The baseline is `99` (request all available layers); `0` selects CPU-only execution. Actual use depends on support. |
| `use_mmap` | Maps the file into virtual memory. iOS defaults to `true`. It does not eliminate physical-memory costs. |
| `n_batch` / `n_ubatch` | Prompt-processing batch sizes. They affect temporary memory. ModelStore clamps them against context and batch limits. |

**Current iOS gate:** AppDelegate disables ggml Metal below iOS 18 or without Apple6 GPU-family support. The build packages `rnllama.metallib` and `ggml-tensor.metallib`.

A memory warning is advisory; it does not guarantee that loading will succeed.

Sources: B, C, F, H.

## 6. Storage and feature boundaries

Local text generation needs no server once the app and model are available.

| Storage | Contents |
|---|---|
| Signed app package | Native code, Hermes bundle, assets and Metal libraries. |
| `Documents/models/` | Imported and downloaded GGUF files. Import copies the file into the app's sandbox. |
| WatermelonDB / SQLite | `pocketpalai.db`: chat sessions, messages, Pal records and other structured data. |
| AsyncStorage | Persistent model/settings metadata. |
| RAM | The live native context and working state. |

**Background behavior:** when auto-release is enabled, ModelStore releases the local context on backgrounding and attempts to reload it on return. Model files and saved conversations remain on disk.

### Main chat and Shortcuts are different paths

```mermaid
flowchart LR
    CHAT["Main chat: React Native"] --> JSI["llama.rn JSI"] --> CPP["llama.cpp: Metal-capable path"]
    INTENT["AskPalIntent"] --> SWIFT["LlamaInferenceEngine.swift"] --> WRAPPER["LlamaContextWrapper.mm: CPU-only configuration"]
```

The Shortcuts path was not validated in the device run. Its Swift-facing wrapper's session save/load methods are currently stubs; do not treat cache comments as working behavior.

**Optional features:** vision needs a compatible model/projector; voice uses additional speech components. Remote-model mode, search tools and downloads can use the network.

**Local inference does not make every feature offline.** For an offline test, select a local model and avoid network tools.

Sources: B, D, E, F.

## 7. Build and launch

Two build pipelines meet inside one signed application.

```mermaid
flowchart TD
    JS["TypeScript + JavaScript"] --> METRO["Metro bundle"]
    METRO --> HERMES["Hermes -O: bytecode in main.jsbundle"]
    NATIVE["Swift + Objective-C++ + C++"] --> BUILD["Xcode + CocoaPods: native code and Metal kernels"]
    HERMES --> APP["Signed PocketPal.app installed on iPhone"]
    BUILD --> APP
    APP --> LAUNCH["AppDelegate / SceneDelegate start React Native"]
    LAUNCH --> BUNDLE["Release reads embedded main.jsbundle"]
```

The Podfile builds llama.rn from source and packages compiled Metal libraries. Personal Team signing permits this device build.

| Local scheme / mode | JavaScript source |
|---|---|
| `PocketPal` / Debug | Local configuration sets `SKIP_BUNDLING=1`. App reads JavaScript from Metro and needs a reachable development server. |
| `PocketPal-Standalone` | Run uses Release. Optimized Hermes bytecode ships inside the app; Metro is unnecessary at runtime. |

**Resolved blocker:** phonemize's large dictionary fails with Hermes `-Og` but compiles with `-O`. A Release-run scheme was added without changing the dependency or disabling Hermes. Signing expiry still applies.

See `ios/BUILD_NOTES.md` for the reproduction commands and build evidence. These scheme settings describe this local checkout, not every PocketPal installation.

Sources: A, F, G, I.

## 8. Development workflow

Keep the working setup. Rebuild native code when the change requires it.

### Fresh checkout

Use package.json's Node requirement (`>=22.21.0`), Yarn `1.22.22`, and the Gemfile's Ruby `3.2.3`. Keep lockfiles, preserve local configuration, and never commit secrets.

```sh
# From the repository root
yarn install --frozen-lockfile   # runs patch-package
bundle install
cd ios && bundle exec pod install
open PocketPal.xcworkspace
```

Open the **workspace**, which includes Pods. Set `ios/.xcode.env.local` to the Node executable path. Fresh clones also need `.env` and the iOS configuration plists/xcconfig; use the current offline setup as reference. Keep the Personal Team, `com.ankit.pocketpal`, and supported entitlements for this personal build.

| Change | Feedback loop |
|---|---|
| UI / TypeScript | With Debug and reachable Metro: run `yarn start` from the repository root, then use Fast Refresh. Otherwise rebuild the standalone scheme. |
| Native / Pod / dependency patch | Apply dependency patches, run `pod install` when needed, then rebuild in Xcode. Fast Refresh cannot replace native binaries. |

### Before opening a PR

Create a feature branch from current `main` without discarding local work. Keep one logical change. For locale changes, edit only `src/locales/en.json`; Weblate owns other locales.

Run from the repository root:

```sh
yarn lint
yarn typecheck
yarn test
```

Then run on a platform and report what was actually checked. Attach screenshots for visible UI changes. Follow `e2e/README.md` for iOS E2E and device runners. A simulator pass does not establish physical Metal behavior.

Sources: F, G, I.

## 9. Debugging and verification

A successful native build is only the first checkpoint.

| Symptom | First checks |
|---|---|
| No JavaScript / Metro error | Scheme and AppDelegate `bundleURL`. The current standalone setup requires Release and an embedded `main.jsbundle`. |
| Hermes encoding failure | Run Metro and hermesc separately. Compare `-Og` with `-O` before another native rebuild. |
| Model will not load | Full path, completed file, architecture support and memory settings. Inspect `initLlama`'s native error. |
| App disappears on load | Device crash / memory-termination logs. Test a smaller model or context; the fit estimate is advisory. |
| Poor output / wrong stops | System prompt, chat template, stop markers and sampling settings. |
| No GPU acceleration | Backend/load logs, `n_gpu_layers`, Metal capability gate and packaged `.metallib` resources. |

### Physical-device acceptance test

1. Install Release and open from its icon.
2. Import/download a compatible GGUF; load it and send a prompt.
3. Stop generation, background the app, return and try again.
4. Force-close; relaunch with Airplane Mode on and Wi-Fi off.
5. Confirm a reply and saved chat; inspect logs for the chosen backend.

This is a test checklist, **not a record of completed tests**.

Sources: B, C, F, G, I.

## 10. Source map and evidence

### A. Entry and UI

- `index.js`
- `App.tsx`
- `src/components/ChatView/`
- `src/screens/ModelsScreen/ModelsScreen.tsx`

### B. Model lifecycle

- `src/store/ModelStore.ts`: `initContext`, `proceedWithInitialization`, `getEffectiveContextInitParams`, `handleAppStateChange`.
- `src/store/generationLease.ts`.
- `src/utils/contextInitParamsVersions.ts`: baseline context settings.

### C. Native inference

- `src/api/completionEngines.ts`
- `node_modules/llama.rn/src/index.ts`
- `node_modules/llama.rn/cpp/jsi/RNLlamaJSI.cpp`
- `node_modules/llama.rn/cpp/rn-completion.cpp`

Dependency files refer to the installed version with repository patches applied.

### D. Chat and storage

- `src/hooks/useChatSession.ts`
- `src/services/agent/AgentRunner.ts`
- `src/store/ChatSessionStore.ts`
- `src/repositories/ChatSessionRepository.ts`
- `src/database/index.ts`

### E. Model files

- `src/services/downloads/DownloadManager.ts`
- `src/screens/ModelsScreen/ModelsScreen.tsx`: `handleAddLocalModel`.
- `src/store/ModelStore.ts`: `getModelFullPath`, `addLocalModel`.

### F. iOS integration

- `ios/Podfile`
- `scripts/build-ios-metallib.sh`
- `ios/PocketPal/AppDelegate.swift`
- `ios/PocketPal/LlamaMetalGate.swift`
- `ios/PocketPal/AskPalIntent.swift`
- `ios/PocketPal/LlamaInferenceEngine.swift`
- `ios/PocketPal/LlamaContextWrapper.mm`

### G. Development

- `package.json`, `Gemfile`, `AGENTS.md`
- `scripts/postinstall.sh`, `patches/`
- `e2e/README.md`
- `ios/BUILD_NOTES.md`
- `ios/PocketPal.xcodeproj/xcshareddata/xcschemes/PocketPal-Standalone.xcscheme`

### H. Primary concept references

Checked when preparing the original guide, 2026-12-20:

- [GGUF specification](https://github.com/ggml-org/ggml/blob/master/docs/gguf.md)
- [llama.cpp](https://github.com/ggml-org/llama.cpp)
- [React Native: Hermes](https://reactnative.dev/docs/hermes)

Repository-specific behavior above comes from the local code.

### I. What was actually verified

In the preceding build session:

- Release compiled, installed and launched on the physical iPhone.
- Embedded Hermes bytecode and Metal libraries were present.
- Runtime logs showed JavaScript execution and successful database startup.
- **Airplane Mode generation and actual GPU inference were not verified.**
- No GGUF was present at the initial app-container check; this is a historical observation, not a claim about current device contents.

The guides add documentation only. They do not change the application.
