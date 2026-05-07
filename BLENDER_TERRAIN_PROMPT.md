# Blender MCP — Terrain Map Prompt

## Prerequisites
1. Buka Blender
2. Addon BlenderMCP sudah terinstall & aktif
3. Di Blender: N → tab BlenderMCP → klik "Connect to Claude"
4. Restart Claude Code (session baru)

## Prompt (Copy-paste ke Claude Code session baru)

```
Aku sudah connect Blender MCP. Tolong buatkan terrain/map WW1 low-poly style di Blender untuk project pesawat 3D aku. Detailnya:

### TERRAIN UTAMA
- Bikin plane 1000x1000 unit, subdivide 100x100
- Apply displacement modifier pakai noise texture (scale 50, depth 3) buat bikin bukit dan lembah
- Ketinggian max gunung sekitar 30-40 unit
- Ada lembah yang bisa jadi sungai (ketinggian negatif)
- Apply modifier, lalu decimate (ratio 0.3) biar low-poly

### PEWARNAAN (Vertex Paint / Material)
- Hijau tua (0x3a6b35) untuk hutan/rumput rendah
- Hijau muda (0x5a8f4a) untuk rumput tinggi
- Coklat (0xc2b280) untuk tanah/pantai
- Abu-abu (0x7a7a6a) untuk bebatuan gunung
- Putih (0xe8e8e0) untuk puncak salju
- Warnai berdasarkan ketinggian vertex

### OBJEK TAMBAHAN
1. Pohon low-poly (100-200 buah):
   - Batang: cylinder kecil coklat
   - Daun: 2-3 cone hijau bertumpuk
   - Scatter di area hijau (ketinggian 0-15)

2. Air/Sungai:
   - Plane biru semi-transparan di ketinggian -2
   - Material: biru (0x1a5276), metallic 0.3, roughness 0.2, alpha 0.8

3. Awan (opsional, 10-20 buah):
   - Kumpulan sphere putih (5-6 per awan)
   - Posisi ketinggian 40-60
   - Scatter random di atas terrain

4. Bangunan WW1 (opsional):
   - 2-3 hangar pesawat sederhana (box + triangle roof)
   - Runway tanah (plane coklat panjang)
   - Posisi di area datar

### STYLE
- Semua flat shading (bukan smooth)
- Low-poly aesthetic
- Warna pastel/muted — cocok sama stylized WW1 plane

### EXPORT
- Export sebagai GLB: File → Export → glTF 2.0 (.glb)
- Save ke: C:\halo\arkan\ww1-plane-3d\public\models\terrain.glb
- Settings export:
  - Format: GLB
  - Include: Selected Objects = OFF (export semua)
  - Mesh: Apply Modifiers = ON
  - Material: Export Materials = ON

### SETELAH EXPORT
Tolong juga:
1. Convert terrain.glb jadi React Three Fiber component pakai gltfjsx:
   ```
   cd c:\halo\arkan\ww1-plane-3d
   npx gltfjsx public/models/terrain.glb --output src/components/TerrainBlender.tsx --types
   ```
2. Buat component wrapper yang load model dan tampilin di scene
3. Di App.tsx, ganti <Terrain /> procedural dengan <TerrainBlender />

File project ada di: C:\halo\arkan\ww1-plane-3d
Model pesawat ada di: C:\halo\arkan\ww1-plane-3d\public\models\stylized_ww1_plane.glb
Terrain procedural existing: C:\halo\arkan\ww1-plane-3d\src\components\scene\Terrain.tsx (jangan hapus, comment aja)
```

## Setelah Terrain Blender Jadi

Update App.tsx:
```tsx
// Comment procedural terrain
// import { Terrain } from "./components/scene/Terrain";

// Uncomment Blender terrain
import { TerrainBlender } from "./components/scene/TerrainBlender";

// Di dalam Canvas, ganti <Terrain /> dengan <TerrainBlender />
```
