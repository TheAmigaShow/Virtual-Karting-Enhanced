# Building locally

These projects integrate new rendering and display code with the original games. This checkout preserves the source for VK1 Final and VK2 Final. A clean clone contains no playable games. The original installation media alone are insufficient for the assembly step. The historical preparation process also used a captured VK1 race state, generated tables and locally compiled 68k includes.

## Inspect the source without game files

Run from the repository root with Python 3.10 or newer. The source check uses the Python standard library and Git.

```sh
python3 check_source.py
```

## Assemble with prepared inputs

The four [input lists](inputs/) name files relative to a separate private directory. For example, a line beginning with `virtualkarting/build/` refers to that path inside the private directory. VK2 also uses some VK1 preparation outputs. Keep these files outside your clone. Only use inputs from a trusted local build that you are entitled to use.

```sh
python3 rebuild.py /path/to/prepared --check
python3 rebuild.py /path/to/prepared --vasm /path/to/vasmm68k_mot
```

Use `--target vk1-aga`, `vk1-rtg`, `vk2-aga` or `vk2-rtg` for a single target. The default builds all four. The check verifies file presence. Assembly takes place in a temporary tree. The script prints SHA-256 hashes and writes the executables under `out/`. Use `--out` to change that directory.

VK1 additionally requires the matching **VK-Tracks.dat** beside the application at runtime. The [track builder](virtualkarting/tools/build_track_stream.py) packs the privately prepared tracks, mipmaps, AI banks and routes. It also generates the matching metadata and expects a populated development tree. VK2 embeds its six circuits in each locally built executable. Keep both games' runnable files private.

## Dependencies

- Use Motorola syntax vasm for m68k with Amiga Hunk executable support. Both builds target the 68030. The assembler's warning about large BSS sections on Kickstart 1.x concerns a system older than the target.
- Supply the [Kalms C2P sources](https://github.com/Kalmalyzer/kalms-c2p) under `virtualkarting/vendor/kalms-c2p/` in the private tree. The fixed 2×2 adaptation in this repository credits the original converter.
- Supply [ptplayer 6.4](https://aminet.net/mus/play/ptplayer.lha) under `virtualkarting/vendor/ptplayer-aminet/`. The include copy of `ptplayer.asm` omits the final assembler END directive so assembly can continue after inclusion.
- Preparation and analysis tools use [Python dependencies](virtualkarting/requirements.txt), [image dependencies](virtualkarting/requirements-mipmap.txt) and SymPy for palette expressions. Compiling the freestanding RTG layout code requires a 68k cross compiler. The project used GCC 14. AROS testing used FS-UAE.

## Where the inputs come from

The manifests were derived from the assembler's dependency output. They contain names only. These are useful starting points for reconstructing a private tree.

| Inputs | Preparation code |
|---|---|
| VK1 hunks and captured runtime state | [Unpacker](virtualkarting/tools/unpack_vk.py), [state reader](virtualkarting/tools/read_uae_state.py), [snapshot builder](virtualkarting/tools/build_live_snapshot.py) |
| VK1 menus, AI and track banks | [Session assets](virtualkarting/tools/prepare_session_assets.py), [presentation](virtualkarting/tools/prepare_presentation_assets.py) |
| Game-derived drawing routines and tables | [Scaler](virtualkarting/tools/build_scaler_port.py), [sky](virtualkarting/tools/build_sky_port.py), [palette](virtualkarting/tools/build_planar_overlay.py), [stores](virtualkarting/tools/build_planar_stores.py), [pixel groups](virtualkarting/tools/build_chunky_groups.py) |
| RTG layout and filtering | [Object builder](virtualkarting/tools/build_rtg_object_allres.py), [extra filtering](virtualkarting/tools/build_filter_extra.py), [ELF converter](virtualkarting/tools/elf_to_vasm.py) |
| VK2 engine and track data | [Hunk adapter](virtualkarting2/native_gen.py), [track extraction](virtualkarting2/decode.py), [circuit builder](virtualkarting2/track_gen.py), [mipmap builder](virtualkarting2/mip_gen.py) |

The native source snapshots are the inputs for `rebuild.py`. The legacy scripts and makefiles document earlier experiments and developer workflows. Some require intermediate captures, older milestones or emulator installations, and some regenerate source in place. Run those in a separate development copy. The public checkout has no automated pipeline from retail media to prepared inputs.

## Reference builds

The assembly check used the prepared inputs from the original development workspace. [Reference hashes](inputs/reference.sha256) identify the four binaries for local comparison. They contain no executable data.

```sh
(cd out && sha256sum -c ../inputs/reference.sha256)
```

## VK2 final title asset

Both VK2 targets use the prepared `virtualkarting2/build/menu1.bin` from the final build. An older copy produces a different executable hash. To regenerate this bitmap in a prepared private workspace, place the VK1 wordmark at `virtualkarting/artwork/enhanced-classic.png` and run `python3 menu_gen.py` from `virtualkarting2` with the decoded menu inputs, Pillow, NumPy and ImageMagick’s `convert` available. The assembly step uses the prepared bitmap directly.
