# Primark-inspired appearance

The landing uses Primark’s two-row desktop header, sharp-edged feature tiles, and aqua and white color direction. The mobile layout places a tall introduction above a two-tile row. Magnetron’s dataset record and evaluation evidence serve as the featured content. The workspace carries the same palette into its existing panels, controls, and navigation.

The Primark UK homepage was inspected in a browser on 14 November 2026 at 1280 × 720 and 390 × 844. It used Primark Basis for feature headings and Arial for category navigation. Primark describes its typeface as custom. Magnetron uses its existing locally licensed Geist and Geist Mono files. [Primark UK homepage](https://www.primark.com/en-gb) · [Primark brand announcement](https://corporate.primark.com/en-gb/a/news/corporate-news/primark-reveals-new-brand-look-and-feel-as-it-launches-its-latest-summer-collection)

## Local verification

- Chrome layout checks at widths of 320, 390, 768, and 1440 px found no page-level horizontal overflow in the landing or the sample workspace. The landing section links and FAQ worked with the keyboard. The workspace CTA opened the project list, and keyboard navigation reached the improvement and evidence screens using an authored fixture.
- The landing uses its existing smooth section jumps and the repository’s vendored Lenis for desktop wheel easing. Touch and horizontal wheel gestures use native scrolling. A black dot follows a fine mouse pointer, with native cursor fallback in forced-colors mode. The previews run on loopback with authored examples. [Lenis documentation](https://github.com/darkroomengineering/lenis)
- [Desktop landing](evidence/landing-desktop.png) · [Mobile landing](evidence/landing-mobile.png) · [Desktop workspace](evidence/workspace-desktop.png) · [Mobile workspace](evidence/workspace-mobile.png)

## Use case gallery

The landing shows 14 targeted industry examples directly below the hero. Each card names the task, gives a concrete dataset example, and highlights the intended business benefit. The horizontal row draws on Apple’s iPhone lineup gallery, inspected in the in-app browser on 14 November 2026 at 1280 × 720 and 390 × 844. The row drifts at 22 CSS pixels per second and reverses at each end. Hover pauses temporarily. Keyboard focus, arrow controls, and direct horizontal input stop autoplay until Play is selected. Reduced-motion preferences disable autoplay by default and keep manual navigation instant. [Apple iPhone lineup](https://www.apple.com/iphone/#explore-header) · [W3C carousel pattern](https://www.w3.org/WAI/ARIA/apg/patterns/carousel/)

Google documents Gemma 3 270M as an example of a compact model for task-specific fine-tuning. The task-prioritization example describes a qualification and serving-cost comparison. Checkpoint control is subject to the base model’s terms. Upfront data and training costs and ongoing serving and refresh costs are included in the FAQ. Magnetron’s scope covers datasets and evaluation evidence for customer-run training, serving, and repeat fine-tuning. [Gemma 3 model card](https://ai.google.dev/gemma/docs/core/model_card_3) · [Gemma Terms of Use](https://ai.google.dev/gemma/terms)

Chrome checks at 320, 390, 768, and 1440 px found no page-level horizontal overflow. Verified the section link, drift, hover, pause and play, button and arrow-key navigation, and native horizontal scrolling at 390 px. The narrow-width browser check used horizontal wheel input. [Desktop gallery](evidence/use-cases-desktop.png) · [Mobile gallery](evidence/use-cases-mobile.png)

The mouse cursor now has a 44 px solid center and a 52 px outline over controls so their labels stay readable. Chrome checks confirmed both sizes, the native pointer over code examples, keyboard focus, wheel easing, and a section link settling even during wheel movement. The reading progress line and raised button motion honor the OS reduced-motion preference in CSS. [Desktop motion preview](evidence/landing-motion-desktop.jpg)
