# Image prompt patterns

## Per-photo surreal edit

```text
Use case: style-transfer
Asset type: one frame in a coherent surreal travel-photo series
Input image: Image 1 is the edit target and composition reference
Primary request: Reinterpret this photograph as a sophisticated surreal editorial image while preserving the source viewpoint, crop, main architecture, perspective, and recognizable landmarks.
Scene changes: <one or two scene-specific transformations>
Recurring subject: exactly one tiny matte-black adult figure seen from behind, plain clothing, anonymous silhouette, placed on <leading line or threshold> as the visual guide.
Style/medium: <series medium>
Lighting/mood: <series mood>
Color palette: <series palette>
Constraints: retain the original composition and architectural identity; no extra people; no visible face; no text; no logo; no watermark; no fantasy costume; no unrelated replacement scene.
```

Repeat the invariants on every edit. Change only the scene-specific transformation and figure placement.

## Cover art

```text
Use case: stylized-concept
Asset type: 9:16 Instagram Reel and Xiaohongshu cover art
Input images: completed series images used only as style, palette, and subject references
Primary request: Create a new surreal editorial scene set at <location>; do not copy a reference composition literally.
Scene/backdrop: monumental architecture, impossible depth, restrained surreal objects, and a coherent sky treatment.
Subject: exactly one tiny matte-black figure seen from behind, walking toward the main threshold.
Composition/framing: 9:16 vertical with strong leading lines and clean negative space for later typography.
Style/medium: match the series medium and texture.
Constraints: no embedded text, no logo, no watermark, no extra people, no close-up face, no collage panels.
```

Generate art without text. Render exact title typography deterministically in the video template.
