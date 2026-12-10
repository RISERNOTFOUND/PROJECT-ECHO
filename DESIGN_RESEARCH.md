# PROJECT ECHO component research matrix

Research was limited to the components needed for this first build. The application has no frontend package manager available, so it uses native HTML/CSS/JavaScript and takes interaction patterns rather than copying component source. Repository status and licenses can change; upstream repositories are linked below.

| Component | Candidate repositories | Selected implementation | License | Dependencies | Performance / mobile | Decision |
|---|---|---|---|---|---|---|
| Sidebar / responsive nav | [shadcn/ui](https://github.com/shadcn-ui/ui), [Mantine](https://github.com/mantinedev/mantine) | Native HTML buttons with CSS drawer and scrim | MIT for shadcn components; MIT Mantine | None in app | CSS transform, safe-area space; mobile drawer | Adapt structure and keyboard close behavior; reject full packages in no-build app |
| AI chat / composer | [assistant-ui](https://github.com/assistant-ui/assistant-ui), [Vercel AI SDK](https://github.com/vercel/ai) | Native textarea, Fetch stream reader, SSE events | MIT | None | Incremental text updates; input set to 16px on mobile | Assistant UI has production streaming, attachments and accessibility patterns but adds React/Radix packages; adapt essentials |
| Message rendering | assistant-ui, [Open WebUI](https://github.com/open-webui/open-webui) | Text-safe `textContent` bubbles | MIT / Open WebUI custom branding license (current) | None | No markdown parser or code highlighter yet | Avoid unsafe HTML and heavy dependencies; markdown is outstanding |
| Settings / forms | [HeroUI](https://github.com/heroui-inc/heroui), [Origin UI](https://github.com/origin-space/originui), [Kibo UI](https://github.com/haydenbleasel/kibo) | Native labels, inputs, file controls, range and color inputs | HeroUI Apache-2.0; other licenses vary by component | None | Native iOS file picker and controls | Use browser controls for reliable touch and minimal JS |
| Dialogs / accessibility | [Radix Primitives](https://github.com/radix-ui/primitives) | Avoid modal; use direct pages and a mobile nav drawer | MIT | None | Less focus-management code than a modal | Settings are a page, not a dialog; no custom modal shipped |
| Motion / loading | [Motion](https://github.com/motiondivision/motion), [Motion Primitives](https://github.com/ibelick/motion-primitives), [Auto Animate](https://github.com/formkit/auto-animate), [GSAP](https://github.com/greensock/GSAP) | CSS orb breathing, arrival and drawer transitions | MIT for Motion/Auto Animate; GSAP has mixed licensing by use | None | Transform/opacity, reduced-motion media rule | Skip animation frameworks; respect reduced motion |
| Background / graphics | [React Bits](https://github.com/DavidHDev/react-bits), [tsParticles](https://github.com/tsparticles/tsparticles), [React Three Fiber](https://github.com/pmndrs/react-three-fiber), [background-snippets](https://github.com/ibelick/background-snippets) | CSS radial lighting and gradient orb | Licenses differ (React Bits MIT; Three.js ecosystem MIT) | None | No canvas, WebGL, GPU particle loop | Reject heavier effects for iPhone battery/performance |
| Upload preview | Browser File API + server Pillow validation | Native file input, object URL preview, backend byte storage | Platform APIs | Pillow backend | JPEG/PNG/WebP, 5 MiB and pixel bounds | Adopted; images kept as bytes only in process |
| Icons | Lucide | Text glyph fallback currently used in a few small controls | ISC | None | No icon bundle | Replace glyphs with inline SVG in polish pass; avoid emoji |

## Visual references

The Linear, Raycast, Arc, Vercel, Notion, Perplexity, Open WebUI, and LobeChat interfaces were treated as category references for compact navigation, low-noise surfaces, readable streaming and restrained motion. No proprietary source, branding, or assets were copied. Current interface identity is an original midnight canvas, violet Echo mark, ambient orb, and ephemeral-session indicator.

## Implementation note

Node and npm are not available in the initial environment. To keep the app directly runnable, the first interface is a single-page native web UI served from FastAPI instead of React/Vite. A React migration can adopt assistant-ui and shadcn primitives if a local Node toolchain is added later.
