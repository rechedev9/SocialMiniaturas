# Base Scene Art-Direction Brief (16:9 Long-Form & 9:16 Shorts)

Use this template when generating or editing the base scene BEFORE importing it into GIMP 3.

## Non-Negotiable Rules
1. **ZERO text, letters, numbers, logos, watermarks, or HUD elements** in the base image. Every crisp overlay goes on its own GIMP 3 layer afterward.
2. **Lighting integration over flat cutouts**: Light the subject with real directional rim light matching the scene (warm gunfire/fire/gold on one edge, cool cyan/blue ambient light on the opposite edge).
3. **One seamless continuous photograph**: Never allow split-screen bars, hard horizontal seams, or cropped heads.
4. **Reserve clean negative space**:
   - **16:9 (`1280x720`)**: Place the main subject on the left third; leave darker cleaner background space in the upper-right for HUD/killfeeds or lower-left for a 1–2 word hook.
   - **9:16 (`1080x1920`)**: Keep the subject centered with full uncropped head and clean sky/background in the top 20%–25%; keep the bottom 20% dark/quiet so YouTube Shorts UI never covers key action.

## Prompt Skeleton (16:9)

```text
Cinematic high-CTR YouTube thumbnail base scene (16:9 horizontal), ultra-sharp, dramatic contrast and depth of field.
Subject (preserve exact likeness from attached reference image): [SUBJECT DESCRIPTION], intense focused expression, wearing [OUTFIT], positioned on the left third angled slightly right.
Lighting: dramatic dual-tone rim lighting — bright warm golden-orange light from [ACTION/LIGHT SOURCE] hitting the right cheek and hair, cool cyan-blue rim light along the left silhouette.
Foreground action (lower-right): [WEAPON / PROP / ACTION] with dynamic sparks, embers, and shallow motion depth.
Background: blurred cinematic [MAP / ENVIRONMENT] with volumetric dust haze and darker moody shadow in the upper-right corner leaving clean negative space.
STRICT: zero text, zero letters, zero numbers, zero logos, zero HUD, zero watermarks.
```

## Prompt Skeleton (9:16 Short)

```text
ONE single continuous seamless 9:16 vertical cinematic YouTube Shorts thumbnail base scene (no split panels, no horizontal divider seams).
Subject (preserve exact likeness from attached reference image): [SUBJECT DESCRIPTION] centered in medium-close portrait with FULL uncropped head and plenty of clean continuous blurred [SKY / ENVIRONMENT] filling the top 25% of the frame.
Lighting: dramatic dual-tone rim lighting — warm golden-orange glow from the lower-right foreground action and cool cyan-blue rim light from the left.
Foreground lower-middle: [WEAPON / PROP / ACTION] angled across the chest with glowing sparks and embers.
Bottom 20%: smooth dark cinematic vignette so YouTube Shorts bottom UI never overlaps key details.
STRICT: zero text, zero letters, zero numbers, zero logos, zero HUD, zero watermarks.
```
