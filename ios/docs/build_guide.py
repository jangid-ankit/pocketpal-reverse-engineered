"""Generate the local, source-based PocketPal iOS PDF. See README.md."""
from pathlib import Path
import math
from xml.sax.saxutils import escape
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor, white
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
FONTS = ROOT / 'src/assets/fonts'
for name, file in [('Inter','Inter-Regular.ttf'),('InterBold','Inter-Bold.ttf'),('Mono','JetBrainsMono-Regular.ttf')]:
    pdfmetrics.registerFont(TTFont(name, str(FONTS / file)))
pdfmetrics.registerFontFamily('Inter', normal='Inter', bold='InterBold', italic='Inter', boldItalic='InterBold')
W,H=595.28,841.89
M=42; CW=W-2*M
NAVY='#142C42'; TEAL='#087F82'; INK='#233C4E'; MUTED='#526878'; LIGHT='#EAF4F3'; PAPER='#FAFBFC'; LINE='#D9E3E8'; GOLD='#AD6820'
c=canvas.Canvas(str(HERE/'PocketPal-iOS-Guide.pdf'),pagesize=(W,H),pageCompression=1)
c.setTitle('PocketPal on iPhone — A visual guide to the code and workflow')
c.setAuthor('PocketPal repository guide')
c.setSubject('Local GGUF inference, iOS architecture, repository map, and development workflow')
page_no=0

def rect(x,y,w,h,fill=white,stroke=None,r=10):
    c.setFillColor(HexColor(fill) if isinstance(fill,str) else fill)
    c.setStrokeColor(HexColor(stroke or fill) if isinstance(stroke or fill,str) else stroke or fill)
    c.roundRect(x,H-y-h,w,h,r,fill=1,stroke=bool(stroke))

def para(text,x,y,w,size=10.5,color=INK,bold=False,leading=None):
    st=ParagraphStyle('p',fontName='InterBold' if bold else 'Inter',fontSize=size,leading=leading or size*1.45,textColor=HexColor(color))
    p=Paragraph(text,st); _,h=p.wrap(w,1000)
    assert y+h < H-35, (page_no,text[:60],y+h)
    p.drawOn(c,x,H-y-h)
    return y+h

def label(text,x,y,size=8.5,color=MUTED):
    return para(text,x,y,CW,size,color)

def arrow(x1,y1,x2,y2,color=TEAL):
    c.setStrokeColor(HexColor(color));c.setFillColor(HexColor(color));c.setLineWidth(1.35)
    c.line(x1,H-y1,x2,H-y2)
    a=math.atan2(y2-y1,x2-x1); l=5
    p=c.beginPath();p.moveTo(x2,H-y2)
    p.lineTo(x2-l*math.cos(a-.45),H-(y2-l*math.sin(a-.45)))
    p.lineTo(x2-l*math.cos(a+.45),H-(y2-l*math.sin(a+.45)));p.close()
    c.drawPath(p,fill=1,stroke=0)

def box(title,body,x,y,w,h,fill=LIGHT):
    rect(x,y,w,h,fill)
    end=para(title,x+13,y+11,w-26,11,TEAL,True)
    if body: end=para(body,x+13,end+5,w-26,9.5)
    assert end<=y+h-7,(page_no,title,end,y+h)

def note(title,body,y,fill=LIGHT):
    rect(M,y,CW,75,fill)
    para(title,M+14,y+11,CW-28,11,TEAL,True)
    para(body,M+14,y+31,CW-28,10)

def page(kicker,title,subtitle,refs):
    global page_no
    if page_no: c.showPage()
    page_no+=1
    rect(0,0,W,H,PAPER,r=0)
    rect(M,34,25,4,TEAL,r=2)
    label('POCKETPAL / iOS FIELD GUIDE',M+36,29,8.2)
    label(kicker.upper(),M,64,9,TEAL)
    para(title,M,87,CW,27,NAVY,True,31)
    para(subtitle,M,133,CW,10.5,MUTED)
    c.bookmarkPage('p'+str(page_no));c.addOutlineEntry(title,'p'+str(page_no),0,False)
    c.setStrokeColor(HexColor(LINE));c.line(M,54,W-M,54)
    label('Source map: '+refs+'  ·  See page 10',M,H-46,7.5)
    label(f'{page_no:02d} / 10',W-85,H-46,7.5)
    c.linkRect('', 'p10', (M,25,350,48), relative=0, thickness=0)

def row(title,body,y,h=60):
    para(title,M,y,155,10.5,TEAL,True)
    para(body,M+166,y,CW-166,10)
    c.setStrokeColor(HexColor(LINE));c.line(M,H-y-h+10,W-M,H-y-h+10)

def code(lines,y,size=8.7):
    height=22+len(lines)*15
    rect(M,y,CW,height,NAVY)
    c.setFillColor(white);c.setFont('Mono',size)
    for i,line in enumerate(lines):
        assert pdfmetrics.stringWidth(line,'Mono',size)<CW-24,line
        c.drawString(M+12,H-y-18-i*15,line)
    return y+height

page('01 / The mental model','An LLM inside your iPhone','PocketPal supplies the interface. llama.cpp runs the model locally.', 'A, B, C, H')
box('React Native + Hermes','Screens, state and chat orchestration. Hermes executes the app’s JavaScript.',M,190,CW,75)
arrow(W/2,265,W/2,286)
box('llama.rn + JSI','JSI (JavaScript Interface) connects JavaScript and C++. Native tasks run model work and return results.',M,286,CW,75)
arrow(W/2,361,W/2,382)
box('llama.cpp + ggml','llama.cpp loads weights and generates tokens. ggml supplies the tensor operations used to evaluate the model.',M,382,CW,75)
arrow(W/2,457,W/2,478)
box('iPhone CPU + Metal GPU','Compute runs on the phone. Metal accelerates supported operations on the GPU.',M,478,CW,75)
note('Two different files, two different jobs','<b>main.jsbundle</b> contains app code. A <b>.gguf</b> contains model data. A standalone app needs the first; local chat also needs the second.',583)
para('Scope: main-app text chat on iOS, with notes on vision, voice and Shortcuts. Based on checkout <b>d09af07c</b> plus your local changes, inspected 20 Dec 2026.',M,683,CW,10,MUTED)

page('02 / Repository map','Where the work happens','Most application behavior lives in TypeScript. Xcode shows the native iOS part.', 'A, B, D, E, F, G')
rows=[
('index.js → App.tsx','Registers PocketPal, mounts providers and navigation.'),
('src/screens/ + components/','Screens and reusable UI. Start with ModelsScreen and ChatView.'),
('src/hooks/useChatSession.ts','Assembles a chat request and consumes streamed agent events.'),
('src/store/','MobX state. ModelStore owns model loading and the active engine; ChatSessionStore owns chat state.'),
('src/services/agent/','AgentRunner coordinates generation and optional tool calls.'),
('src/api/completionEngines.ts','One completion interface with separate local and remote implementations.'),
('src/database/ + repositories/','WatermelonDB schema, migrations and durable chat writes.'),
('ios/','App launch, native wrappers, signing, CocoaPods and Xcode schemes.'),
('patches/ + scripts/','Dependency fixes and build helpers. postinstall applies patches; preserve them.'),
]
y=187
for title,body in rows:
    row(title,body,y,54);y+=54
note('Read the core in this order','ModelsScreen → ModelStore → useChatSession → AgentRunner → LocalCompletionEngine → llama.rn. Paths in this guide are relative to the repository root.',685)

page('03 / From file to model','What “Load model” does','Downloading stores bytes on disk. Loading creates a live inference context.', 'B, C, E, H')
box('GGUF file','Tensor weights + metadata. Usually includes tokenizer data and a chat template. The runtime must support the model’s architecture.',M,185,CW,82)
box('Import from Files','Copy into Documents/models/local/',M,289,244,75)
box('Download in app','DownloadManager writes the selected model file.',M+267,289,244,75)
arrow(M+122,364,M+122,380);arrow(M+389,364,M+389,380)
c.setStrokeColor(HexColor(TEAL));c.line(M+122,H-380,M+389,H-380)
arrow(W/2,380,W/2,396)
steps=[('1 · Resolve + check','ModelStore resolves the path and model metadata, then checks memory and optional vision/draft requirements.'),('2 · Serialize the switch','A context-operation queue releases the old model before loading another. Newer load requests supersede stale ones.'),('3 · Create the context','initLlama({model: path, ...settings}) calls native loading. CPU/GPU choices, context size and cache settings apply here.'),('4 · Ready to generate','Store the LlamaContext and wrap it in LocalCompletionEngine. Configure stop tokens and model capabilities.')]
y=396
for i,(t,b) in enumerate(steps):
    box(t,b,M,y,CW,68)
    if i<3: arrow(W/2,y+68,W/2,y+77)
    y+=77
para('<b>GGUF is a format, not a compatibility guarantee.</b> A file can be too large, incomplete, or use an architecture the installed runtime does not support.',M,720,CW,10,MUTED)

page('04 / One chat turn','From your message to tokens','A token is a text piece, not always a whole word. Replies arrive as streamed chunks.', 'B, C, D')
items=[('01','Own the engine','A generation lease gives this run exclusive use of its engine. Model changes and Stop can abort it.'),('02','Prepare','A Pal is a saved assistant setup. Save input; combine its system prompt, chat history, new input and generation settings.'),('03','Format','AgentRunner calls LocalCompletionEngine. llama.rn’s chat template turns role-labelled messages into the model’s prompt syntax and stop markers.'),('04','Evaluate + sample','Tokenize and evaluate the prompt, then repeatedly sample a next token. Temperature controls randomness; n_predict caps output tokens.'),('05','Stream + save','Native callbacks return text, reasoning or tool-call data. The hook updates visible state and finalizes stored chat steps.')]
y=187
for n,t,b in items:
    rect(M,y,36,36,TEAL)
    para(n,M+8,y+9,24,11,'#FFFFFF',True)
    para(t,M+52,y, CW-52,12,NAVY,True)
    para(b,M+52,y+22,CW-52,10)
    if n!='05': arrow(M+18,y+40,M+18,y+85)
    y+=96
box('Inside the native generation loop','Evaluate → sample token → emit text → repeat until end token, stop rule, limit or cancellation. With tools enabled, AgentRunner can feed a tool result into a follow-up generation.',M,681,CW,85)

page('05 / Memory and Metal','A model needs more than disk space','The GGUF file size is only one part of the working memory requirement.', 'B, C, F, H')
widths=[180,135,196];titles=['Model weights','KV cache','Working buffers + app']
x=M
for w,t,fill in zip(widths,titles,[TEAL,NAVY,'#5F788A']):
    rect(x,191,w,60,fill,r=0);para(t,x+12,208,w-24,10,'#FFFFFF',True);x+=w
label('Conceptual components — widths are illustrative, not measured.',M,260,8.5)
label('KV cache reuses attention state from processed tokens, avoiding repeated work.',M,277,9)
row('Quantization','Stores weights with fewer bits. Often reduces file size and memory, with a quality tradeoff. The exact quantization matters.',298,76)
row('n_ctx','Token capacity for the active context. Larger contexts generally need more KV-cache memory. This is not the number of saved chats.',374,76)
row('n_gpu_layers','Requests GPU offload. The baseline is 99 (request all available layers); 0 selects CPU-only execution. Actual use depends on support.',450,76)
row('use_mmap','Maps the file into virtual memory. iOS defaults to true. This does not make the model free of physical-memory costs.',526,76)
row('n_batch / n_ubatch','Prompt-processing batch sizes. They affect temporary working memory. ModelStore clamps them against context and batch limits.',602,76)
para('<b>Current iOS gate:</b> AppDelegate disables ggml Metal below iOS 18 or without Apple6 GPU-family support. The build packages rnllama.metallib and ggml-tensor.metallib. A memory warning is advisory; it is not a guarantee the load will succeed.',M,700,CW,10,MUTED)

page('06 / Storage and boundaries','What stays on the phone','Local text generation needs no server once the app and model are available.', 'B, D, E, F')
box('App package','Signed native code, Hermes bundle, assets and Metal libraries.',M,187,244,86)
box('Documents/models/','Imported and downloaded GGUF files. Import copies the file into the app’s sandbox.',M+267,187,244,86)
box('WatermelonDB / SQLite','pocketpalai.db stores chat sessions, messages, Pal records and other structured data.',M,289,244,92)
box('AsyncStorage + RAM','AsyncStorage persists model/settings metadata. RAM holds the live native context and working state.',M+267,289,244,92)
para('<b>Background behavior:</b> when auto-release is enabled, ModelStore releases the local context on backgrounding and attempts to reload it on return. The model file and saved conversations remain on disk.',M,405,CW,10.5)
row('Main chat','React Native → llama.rn JSI → llama.cpp. This is the Metal-capable path described in this guide.',482,66)
row('Shortcuts','AskPalIntent → LlamaInferenceEngine.swift → LlamaContextWrapper.mm. A separate native path configured for CPU-only. Not validated in our device run.',548,78)
row('Optional features','Vision needs a compatible model/projector. Voice uses additional speech components. Remote-model mode, search tools and downloads can use the network.',626,78)
para('<b>Local inference ≠ every feature is offline.</b> For an offline test, select a local model and avoid network tools. The Swift wrapper’s session save/load methods are currently stubs; do not treat its cache comments as working behavior.',M,721,CW,9.5,MUTED)

page('07 / Build and launch','How standalone iOS works','Two build pipelines meet inside one signed application.', 'A, F, G, I')
box('TypeScript + JavaScript','Metro resolves modules and produces a bundle.',M,186,244,76)
box('Swift / Objective-C++ / C++','Xcode and CocoaPods compile native code.',M+267,186,244,76)
arrow(M+122,262,M+122,285);arrow(M+389,262,M+389,285)
box('Hermes compiler · -O','Release turns the bundle into bytecode, packaged as main.jsbundle.',M,285,244,83)
box('Native code + GPU kernels','Podfile builds llama.rn from source and packages compiled Metal libraries.',M+267,285,244,83)
arrow(M+122,368,W/2,408);arrow(M+389,368,W/2,408)
box('PocketPal.app · signed + installed','Personal Team signing permits this device build. At launch, AppDelegate / SceneDelegate start React Native; Release reads the bundled main.jsbundle.',M,408,CW,88)
row('PocketPal / Debug','Your local configuration sets SKIP_BUNDLING=1. The app reads JavaScript from Metro and needs a reachable development server.',530,79)
row('PocketPal-Standalone','Run uses Release. Optimized Hermes bytecode ships inside the app; Metro is unnecessary at runtime.',609,70)
para('<b>The resolved blocker:</b> phonemize’s large dictionary fails with Hermes -Og but compiles with -O. We added a Release-run scheme rather than changing the dependency or disabling Hermes. Signing expiry still applies.',M,705,CW,10,MUTED)

page('08 / Development workflow','Use the smallest useful feedback loop','Keep the existing working setup. Rebuild native code when the change requires it.', 'F, G, I')
para('<b>Setup on a fresh checkout</b> · Use package.json’s Node requirement (≥22.21.0), Yarn 1.22.22 and the Gemfile’s Ruby 3.2.3. Keep lockfiles. Preserve local config and never commit secrets.',M,184,CW,10.5)
code(['# From the repository root','yarn install --frozen-lockfile   # runs patch-package','bundle install','cd ios && bundle exec pod install','open PocketPal.xcworkspace'],245)
para('Open the <b>.xcworkspace</b>, which includes Pods. Set .xcode.env.local to your Node path. Fresh clones also need .env and the iOS configuration plists/xcconfig; use the current offline setup as reference. Keep your Personal Team, com.ankit.pocketpal and supported entitlements.',M,356,CW,10)
box('UI or TypeScript change','With Debug + reachable Metro: yarn start, then Fast Refresh. Otherwise rebuild the standalone scheme.',M,426,244,101)
box('Native / Pod / patch change','Apply dependency patches, run pod install when needed, then rebuild in Xcode. Fast Refresh cannot replace native binaries.',M+267,426,244,101)
para('<b>Before opening a PR</b> · Create a feature branch from current main without discarding local work. Keep one logical change. Edit only en.json for locale changes; Weblate owns other locales.',M,553,CW,10.5)
code(['yarn lint','yarn typecheck','yarn test'],617)
para('Then run on a platform and report what you actually checked. Attach screenshots for visible UI changes. For iOS E2E and device runners, follow e2e/README.md; a simulator pass does not establish physical Metal behavior.',M,705,CW,10,MUTED)

page('09 / Debugging and verification','Find the failing layer first','A successful native build is only the first checkpoint.', 'B, C, F, G, I')
rows=[('No JavaScript / Metro error','Check scheme and AppDelegate bundleURL. Standalone requires Release plus an embedded main.jsbundle.'),('Hermes encoding failure','Run Metro and hermesc separately. Compare -Og with -O before spending time on another native rebuild.'),('Model will not load','Check full path, completed file, architecture support and memory settings. Inspect initLlama’s native error.'),('App disappears on load','Inspect device crash / memory-termination logs. Test a smaller model or context; the app’s fit estimate is advisory.'),('Poor output / wrong stops','Inspect system prompt, model chat template, stop markers and sampling settings before changing UI code.'),('No GPU acceleration','Inspect backend/load logs, n_gpu_layers, the Metal capability gate and packaged .metallib resources.')]
y=187
for a,b in rows:row(a,b,y,69);y+=69
rect(M,618,CW,133,LIGHT)
para('Physical-device acceptance test',M+14,630,CW-28,11,TEAL,True)
para('1. Install Release and open from its icon.<br/>2. Import/download a compatible GGUF; load it and send a prompt.<br/>3. Stop generation, background the app, return and try again.<br/>4. Force-close; relaunch with Airplane Mode on and Wi-Fi off.<br/>5. Confirm a reply and saved chat; inspect logs for the chosen backend.',M+14,653,CW-28,10)

page('10 / Reading map and evidence','Keep this beside the code','References identify the inspected paths and symbols, not a generic React Native layout.', 'Repository snapshot + primary references')
refs=[
('A · Entry + UI','index.js; App.tsx; src/components/ChatView/; src/screens/ModelsScreen/ModelsScreen.tsx'),
('B · Model lifecycle','src/store/ModelStore.ts: initContext, proceedWithInitialization, getEffectiveContextInitParams, handleAppStateChange; generationLease.ts'),
('C · Native inference','src/api/completionEngines.ts; node_modules/llama.rn/src/index.ts; cpp/jsi/RNLlamaJSI.cpp; cpp/rn-completion.cpp (last two under llama.rn)'),
('D · Chat + storage','src/hooks/useChatSession.ts; src/services/agent/AgentRunner.ts; src/store/ChatSessionStore.ts; src/repositories/ChatSessionRepository.ts; src/database/index.ts'),
('E · Model files','src/services/downloads/DownloadManager.ts; ModelsScreen.handleAddLocalModel; ModelStore.getModelFullPath / addLocalModel'),
('F · iOS integration','ios/Podfile; scripts/build-ios-metallib.sh; ios/PocketPal/{AppDelegate.swift, LlamaMetalGate.swift, LlamaInferenceEngine.swift, LlamaContextWrapper.mm}'),
('G · Development','package.json; Gemfile; scripts/postinstall.sh; patches/; AGENTS.md; e2e/README.md; ios/BUILD_NOTES.md'),
]
y=182
for a,b in refs:
    para(a,M,y,CW,10,TEAL,True);para(b,M,y+17,CW,8.6);y+=62
para('<b>H · Concepts:</b> <link href="https://github.com/ggml-org/ggml/blob/master/docs/gguf.md" color="#087F82">GGUF specification</link> · <link href="https://github.com/ggml-org/llama.cpp" color="#087F82">llama.cpp</link> · <link href="https://reactnative.dev/docs/hermes" color="#087F82">React Native / Hermes</link>. Primary references checked 20 Dec 2026. Repository behavior above comes from the local code.',M,624,CW,9)
para('<b>I · Verified in the preceding build session:</b> Release compiled, installed and launched on your iPhone. Embedded Hermes bytecode and Metal libraries were present; the app opened its database. Airplane Mode generation and actual GPU inference were not verified. No GGUF was present at the initial container check.',M,676,CW,9)
para('Version snapshot: PocketPal 1.25.1 · React Native 0.87.1 · llama.rn 0.13.0-rc.11. This guide adds documentation only; it does not change the app.',M,747,CW,8,MUTED)
c.save()
print(HERE/'PocketPal-iOS-Guide.pdf')
