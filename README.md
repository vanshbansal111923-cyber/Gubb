# The Marching Bridge — Hybrid Pipeline (Claude 3D World + Gemini Characters & Sunlit Lighting)

Combines the full 3D Blender Cycles environment, beveled limestone towers, interlocking 3D iron chains, animated river, park swing set, and camera choreography with 2× supersampled 2.5D stylized stick-bean characters, sunlit daytime lighting, true-alpha cel clouds, volumetric god rays, and popping captions.

## Key Fixes & Upgrades Included
1. **Upright Cylindrical Billboards:** Characters stand strictly vertical (`Rx(90°) + yaw-to-camera`) instead of tilting with camera pitch/roll — zero boot clipping and grounded cutout shadows.
2. **True-Alpha Cel Clouds:** 2× supersampled RGBA clouds eliminate the neon-magenta edge halo.
3. **Calibrated Proportions & Signboards:** `GUY_H = 1.98m` matches waist-height railings and the 3.6m swing set; single cleanly-planted comedy signboards (`WALK BADLY!`, `CAPACITY: 1,000 MEN`) framed cleanly in 9:16.
4. **Full Character Acting Wired In:** Proper `facing` per shot, dynamic `hat_pop` on bouncing soldiers & falling Captain, animated laughing `mouth_open`, nervous `sweat` drops, red-hot snapping iron link + snap flash + 56 sparks, swing resonance pulse rings + white arc beads, and the Captain's bobbing plumed bicorn hat in the river.
5. **Sunlit Daytime Lighting & Memory Safety:** Balanced linear albedos for `Standard` view transform, vibrant turquoise-azure river water, bounded LRU texture cache (`max_keep=85`), and 9-shot `contact_sheet.png` QA output.

## How to Render on GitHub (Phone or PC)
1. Create a public GitHub repository (free Actions minutes, 20 parallel runners).
2. Either unzip and upload all files directly (keeping `.github/workflows/render.yml`), **or** create `.github/workflows/render.yml` with the workflow file and upload `marching_bridge_hybrid.zip` untouched.
3. Open **Actions** → **Render Marching Bridge Hybrid** → **Run workflow** → run **preview** first (~15–20 min), inspect `marching_bridge_hybrid_preview.mp4` and `contact_sheet.png`, then run **full** (`1080×1920`).
