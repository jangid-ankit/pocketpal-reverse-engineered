# PocketPal iOS audio tutorial

A spoken, sequential repository walkthrough. This is a **narration script for TTS**, not an audio recording or a transcript of a recorded session.

## Start here

- [Full TTS narration](PocketPal-iOS-Narration.txt): plain UTF-8 text, about **3,901 words**.
- [Individual chapters](chapters/): eighteen numbered text files for smaller TTS inputs.
- Estimated listening time: **24–30 minutes**, excluding navigation and pauses. The duration depends on your TTS voice and speed.
- The existing [Markdown guide](../PocketPal-iOS-Guide.md) and [PDF](../PocketPal-iOS-Guide.pdf) provide diagrams and a compact reference.

Load the narration into your TTS model, or synthesize the numbered chapter files separately and play them in order. Keep this navigation sheet beside your editor. The text contains spoken pause requests; it does **not** insert timed silence. Pause playback yourself when navigating or answering a checkpoint.

For models with tighter input limits, split a chapter at paragraph boundaries. There is no SSML or provider-specific markup to remove. Feed the `.txt` files to TTS, not this navigation table.

## Setup and scope

Open the repository root in a code editor, and the iOS workspace in Xcode. This is a read-along first pass: it does not require editing code or running commands during the narration.

The script was checked against **`7c32e27c`, on 2026-12-21**. Versions remain PocketPal 1.25.1, React Native 0.87.1, and llama.rn 0.13.0-rc.11. The earlier visual guide describes an older snapshot. In this checkout, native Shortcuts files are under **`ios/PocketPal/AppIntents/`**. Xcode's group paths can look different from filesystem paths.

All paths below are relative to the **repository root**. Spoken “source” means `src`; spoken function names correspond to the exact search strings below. Search within the named file, and use the declaration or call described in the audio. Do not rely on line numbers.

## Listening and navigation map

The start times are rough planning estimates at 145 words per minute, not audio timestamps. They exclude pauses.

| Chapter | Approximate start | TTS input | Main topic |
|---|---|---|---|
| 01 | 00:00 | [01.txt](chapters/01.txt) | Get oriented |
| 02 | 01:40 | [02.txt](chapters/02.txt) | Technology stack |
| 03 | 03:07 | [03.txt](chapters/03.txt) | iOS launch |
| 04 | 04:26 | [04.txt](chapters/04.txt) | React application |
| 05 | 05:37 | [05.txt](chapters/05.txt) | Import a GGUF |
| 06 | 07:00 | [06.txt](chapters/06.txt) | Records, paths and downloads |
| 07 | 08:25 | [07.txt](chapters/07.txt) | Load the context |
| 08 | 09:48 | [08.txt](chapters/08.txt) | Memory and GPU |
| 09 | 11:23 | [09.txt](chapters/09.txt) | Send a message |
| 10 | 12:45 | [10.txt](chapters/10.txt) | Ownership and Stop |
| 11 | 14:10 | [11.txt](chapters/11.txt) | Runner and engines |
| 12 | 15:38 | [12.txt](chapters/12.txt) | JavaScript to native |
| 13 | 16:58 | [13.txt](chapters/13.txt) | Native computation |
| 14 | 18:37 | [14.txt](chapters/14.txt) | Streaming and persistence |
| 15 | 19:58 | [15.txt](chapters/15.txt) | Background and reload |
| 16 | 21:10 | [16.txt](chapters/16.txt) | Optional paths |
| 17 | 22:37 | [17.txt](chapters/17.txt) | iOS build |
| 18 | 24:43 | [18.txt](chapters/18.txt) | Development and verification |

## Exact file stops and search terms

### 01. Get oriented

- `package.json`
- `App.tsx`

### 02. Technology stack

- `package.json` — `dependencies`, `scripts`, `postinstall`
- `scripts/postinstall.sh` — `patch-package`

### 03. iOS launch

- `ios/PocketPal/AppDelegate.swift` — `didFinishLaunchingWithOptions`, `SceneDelegate`, `bundleURL`

### 04. React application

- `index.js` — `registerComponent`
- `App.tsx` — `NavigationContainer`, `Drawer.Navigator`, `SwitchPoint`

### 05. Import a GGUF

- `src/screens/ModelsScreen/ModelsScreen.tsx` — `handleAddLocalModel`, `copyFile`, `addLocalModel`

### 06. Records, paths and downloads

- `src/store/ModelStore.ts` — `addLocalModel`, `getModelFullPath`, `makePersistable`
- `src/services/downloads/DownloadManager.ts` — `downloadFile`

### 07. Load the context

- `src/store/ModelStore.ts` — `initContext`, `contextOperationMutex`, `pendingModelId`, `proceedWithInitialization`, `initLlama`

### 08. Memory and GPU

- `src/store/ModelStore.ts` — `getEffectiveContextInitParams`, `n_ctx`, `n_gpu_layers`, `use_mmap`
- `src/utils/contextInitParamsVersions.ts` — `createDefaultContextInitParams`
- `ios/PocketPal/LlamaMetalGate.swift` — `disablesGgmlMetal`

### 09. Send a message

- `src/screens/ChatScreen/ChatScreen.tsx` — `useChatSession`, `onSendPress`
- `src/hooks/useChatSession.ts` — `handleSendPress`, `sendUnderLease`, `prepareCompletion`

### 10. Ownership and Stop

- `src/store/generationLease.ts` — `GenerationSlot`
- `src/hooks/useChatSession.ts` — `lease.end()`
- `src/store/ModelStore.ts` — `_releaseContextInternal`

### 11. Runner and engines

- `src/services/agent/AgentRunner.ts` — `runAgent`, `.completion(`
- `src/api/completionEngines.ts` — `LocalCompletionEngine`, `OpenAICompletionEngine`

### 12. JavaScript to native

- `node_modules/llama.rn/src/index.ts` — `initLlama`, `installJsi`, `async completion(`, `getFormattedChat`, `llamaCompletion`

### 13. Native computation

- `node_modules/llama.rn/cpp/jsi/RNLlamaJSI.cpp` — `llamaCompletion`, `createPromiseTask`, `invokeAsync`
- `node_modules/llama.rn/cpp/rn-completion.cpp` — `llama_decode`, `common_sampler_sample`, `common_token_to_piece`

### 14. Streaming and persistence

- `src/hooks/useChatSession.ts` — `for await (const event of events)`
- `src/store/ChatSessionStore.ts` — `updateActiveStepStreaming`, `applyStreamingUpdate`, `finalizeActiveStep`
- `src/repositories/ChatSessionRepository.ts` — `updateMessage`
- `src/database/index.ts` — `SQLiteAdapter`, `dbName`

### 15. Background and reload

- `src/store/ModelStore.ts` — `handleAppStateChange`, `checkAndReloadAutoReleasedModel`, `wasAutoReleased`

### 16. Optional paths

- `ios/PocketPal/AppIntents/AskPalIntent.swift` — `perform`
- `ios/PocketPal/AppIntents/LlamaInferenceEngine.swift` — `loadModel`, `n_gpu_layers`
- `ios/PocketPal/AppIntents/LlamaContextWrapper.mm` — `saveSession`, `loadSession`
- `src/store/ModelStore.ts` — `initMultimodal`
- `src/store/ASRStore.ts`
- `src/store/TTSStore.ts`
- `src/store/VoiceModeStore.ts`

### 17. iOS build

- `ios/Podfile` — `RNLLAMA_BUILD_FROM_SOURCE`, `Build llama.rn Metal kernels`
- `scripts/build-ios-metallib.sh` — `metallib`
- `ios/PocketPal.xcodeproj/xcshareddata/xcschemes/PocketPal-Standalone.xcscheme` — `LaunchAction`
- `ios/BUILD_NOTES.md`

### 18. Development and verification

- `AGENTS.md`
- `package.json` — `lint`, `typecheck`, `test`
- `src/locales/en.json`
- `e2e/README.md`

## What the tutorial does and does not establish

The narrative follows code paths; it is not a fresh end-to-end device test. Earlier checks verified Release compilation, installation, launch, embedded Hermes bytecode and Metal libraries, and database startup. Offline model generation, actual GPU inference and Shortcuts behavior were not established by those checks.

The acceptance steps in the final chapter are a proposed exercise, not completed test results. Preserving that distinction matters when sharing this script with another AI agent.

## Maintain the narration

Edit `PocketPal-iOS-Narration.txt` as the canonical text, then regenerate the chapter copies from the repository root:

```sh
python3 ios/docs/audio-tutorial/export_chapters.py
```

The splitter uses only Python's standard library. If content or structure changes, update this navigation sheet and its approximate timings as well. No application files or dependencies are changed by the tutorial.
