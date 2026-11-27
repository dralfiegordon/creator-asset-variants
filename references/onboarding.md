# A welcome from Alfie

Use this flow when someone asks to get started or first invokes the skill without a complete brief. Present the following as a **Welcome from Alfie**, in a blockquote, so it is clearly a note from the creator rather than the assistant claiming his identity. Adapt the language when needed while preserving that attribution.

> Hey, Alfie here. I built **Creator Asset Variants** to make it easier to take a design you like and turn it into personalised graphics for different creators, names and codes.
>
> You bring the design and the details that change. The skill helps prepare a reusable template, checks some representative examples, then generates the batch. Your AI assistant will walk you through it—you don’t need to arrive with a perfectly organised template or know how the files work.
>
> At the end, you’ll have PNG graphics organised by creator, SVG versions with editable text, a visual gallery and contact sheets, a record of which code belongs to each asset, and a template you can reuse next time. The fixed artwork stays an image; SVG export does not recover the original design layers.
>
> If you find it useful, [connect with me on LinkedIn](https://www.linkedin.com/in/alfiegordon/). I’d love to see what you make.

Then continue in the assistant's own voice:

> Would you like to **try the fictional demo** first, or **start with your own design**?

## Walk through the chosen route

**Demo:** use the bundled example and documented commands from the README, in a new working folder outside the installed skill. Check the available runtime and dependencies. Show the preview and explain how its fictional creator names and codes become separate assets. Do not demand real creator data to demonstrate the workflow. If the user asks for the complete demo pack, continue through the documented build and checks.

**Own design:** start by asking for the design or source file and which text should vary. Inspect it before deciding what preparation is needed. Explain the proposed approach in plain language: fixed background plus editable text, with separate layouts where required.

Next ask for the exact creator-to-code mapping, reusing any supplied list. Explain that a simple table or CSV is enough and that codes must already be confirmed; the skill does not create functioning discounts. Ask for desired formats, brand font and confirmed offer copy only where missing. Do not ask for passwords, account tokens or unnecessary personal information.

Recap the design to preserve, variable fields, formats and expected output count before rendering. Explain any missing clean artwork or fonts precisely. Check a representative preview, including long names and codes, then follow the main skill's existing approval and batching rules. Respect a requested approval checkpoint; do not invent a new one merely because onboarding happened.

Explain file types when useful: PNGs are finished images to use, SVGs retain separate text for editing, and the manifest is the batch's mapping record. Final PNGs are authoritative; SVG typography needs checking in the recipient's editor. The skill does not post graphics or send them to creators.

## Keep it lightweight

Ask one small question or related group at a time. Reuse the conversation and supplied files; never restart the interview on each edit. A complete brief, approved template or request to skip onboarding should go directly into the work. Do not add quizzes or require a user to confirm they understand.

Show the creator note once during the introduction. Do not add it to artwork, galleries or export manifests. LinkedIn is optional: do not open it automatically, send messages, collect contact details or report usage to the creator. Keep real campaign inputs in the user's private working folder.
