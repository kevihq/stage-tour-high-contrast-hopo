"""Install or restore the STAGE TOUR high-contrast HO/PO accessibility patch."""

from argparse import ArgumentParser
from hashlib import file_digest
from math import hypot
from pathlib import Path
import shutil
from struct import Struct, pack
from tempfile import TemporaryDirectory

ASSETS = "sharedassets1.assets"
STREAM = ASSETS + ".resS"
HASHES = {
    ASSETS: (
        "ae2ed521234ac06394bdd44b07a77423b88e2a06d26290346beef161cfd7af2a",
        "fcff279171d153022597d8279bc69e4f629593b506cb4a021cd65677c4a1470a",
    ),
    STREAM: (
        "6db1c72f55234d52817a0a61ea6bc8b44cf807c2345b737895b384a82e104105",
        "23169fdc83ab7213a942b5d15ee0153de0f36d09b8588ae68a0b6e6d8f5cbdd5",
    ),
}

# This layout is specific to Steam build 27266962. Each row gives the vertex
# stream offset and the offsets of the mesh and submesh Y bounds in ASSETS.
MESHES = (
    (526990416, 1708384, 1719692),  # Blue
    (527172400, 1767344, 1778652),  # Stage Power
    (527263056, 1794784, 1806092),  # Orange
    (527834352, 2024048, 2035356),  # Green
    (528325840, 2243468, 2254776),  # Red
    (528401520, 2265664, 2276972),  # Yellow
)
VERTEX = Struct("<3f4e4e2e")
VERTEX_COUNT = 1114


def sha256(path):
    with path.open("rb") as file:
        return file_digest(file, "sha256").hexdigest()


def verified_backup(folder, name):
    path = folder / name
    if not path.is_file() or sha256(path) != HASHES[name][0]:
        raise ValueError(f"The original backup of {name} is missing or invalid.")
    return path


def unit(x, y, z):
    length = hypot(x, y, z)
    return x / length, y / length, z / length


def white_center(vertices):
    shoulder_height = 0.040
    cap_scale = 0.22
    result = bytearray(vertices)
    flattened = whitened = 0
    for index, vertex in enumerate(VERTEX.iter_unpack(vertices)):
        x, y, z, nx, ny, nz, nw, tx, ty, tz, tw, u, v = vertex
        offset = index * VERTEX.size
        if y > shoulder_height:
            normal = unit(nx, ny / cap_scale, nz)
            tangent = unit(tx, ty * cap_scale, tz)
            VERTEX.pack_into(
                result, offset, x, shoulder_height + (y - shoulder_height) * cap_scale, z,
                *normal, nw, *tangent, tw, u, v,
            )
            flattened += 1
        elif 0.019 <= y and 0.234 <= u <= 0.367 and 0.312 <= v <= 0.462:
            # Redirect the dark shoulder to the existing white cap area in the texture atlas.
            VERTEX.pack_into(result, offset, *vertex[:-2], 0.1006 + 0.018 * x, 0.3877 + 0.020 * z)
            whitened += 1
    if (flattened, whitened) != (256, 288):
        raise ValueError("Unexpected HO/PO mesh layout.")
    return result


def patch_assets(folder):
    with (folder / ASSETS).open("r+b") as assets, (folder / STREAM).open("r+b") as stream:
        for stream_offset, mesh_bounds, submesh_bounds in MESHES:
            stream.seek(stream_offset)
            vertices = white_center(stream.read(VERTEX_COUNT * VERTEX.size))
            heights = [vertex[1] for vertex in VERTEX.iter_unpack(vertices)]
            low, high = min(heights), max(heights)
            for bounds_offset in (mesh_bounds, submesh_bounds):
                assets.seek(bounds_offset)
                assets.write(pack("<f", (high + low) / 2))
                assets.seek(bounds_offset + 12)
                assets.write(pack("<f", (high - low) / 2))
            stream.seek(stream_offset)
            stream.write(vertices)


def change_assets(data, backup, installing):
    current = {name: sha256(data / name) for name in HASHES}
    for name, digest in current.items():
        if digest not in HASHES[name]:
            raise ValueError(
                f"{name} does not match Steam build 27266962 or this patch. "
                "The game files were left as they were."
            )
    target_index = 1 if installing else 0
    target = {name: digests[target_index] for name, digests in HASHES.items()}
    pending = [name for name in HASHES if current[name] != target[name]]
    if not pending:
        if installing:
            for name in HASHES:
                verified_backup(backup, name)
            print("The patch is already installed and both backups are valid.")
        else:
            print("The original assets are already installed.")
        return

    with TemporaryDirectory(prefix="work-", dir=backup) as temp:
        stage = Path(temp)
        for name in (HASHES if installing else pending):
            original, _ = HASHES[name]
            saved = backup / name
            staged = stage / name
            if installing and current[name] == original:
                shutil.copyfile(data / name, staged)
                if sha256(staged) != original:
                    raise ValueError(f"{name} changed during the copy. Close the game and let Steam finish updating.")
                staged.replace(saved)
            shutil.copyfile(verified_backup(backup, name), staged)

        if installing:
            patch_assets(stage)
        for name in pending:
            if sha256(stage / name) != target[name]:
                raise ValueError(f"Verification failed for {name}. The game files were left as they were.")
        # Only replacements before the last one can need rolling back.
        previous_files = {name: stage / f"{name}.previous" for name in pending[:-1]}
        for name, previous in previous_files.items():
            shutil.copyfile(data / name, previous)
            if sha256(previous) != current[name]:
                raise ValueError(f"{name} changed during preparation. Let Steam finish updating and try again.")
        if any(sha256(data / name) != current[name] for name in HASHES):
            raise ValueError("The game files changed during preparation. Let Steam finish updating and try again.")

        replaced = []
        try:
            for name in pending:
                (stage / name).replace(data / name)
                replaced.append(name)
        except OSError as error:
            if not replaced:
                raise
            try:
                for name in reversed(replaced):
                    live_file = data / name
                    if sha256(live_file) != target[name]:
                        raise ValueError(f"{name} changed after the replacement.")
                    previous_files[name].replace(live_file)
            except (OSError, ValueError) as rollback_error:
                raise ValueError(
                    f"Replacement failed: {error}\n"
                    f"Rollback failed: {rollback_error}\n"
                    "Close the game, let Steam finish updating, and rerun the same command."
                ) from rollback_error
            raise ValueError(f"Replacement failed: {error}\nThe completed replacements were rolled back.") from error

    if installing:
        print("High-contrast HO/POs installed.")
        print(f"Original assets backed up in: {backup}")
    else:
        print("Original STAGE TOUR assets restored.")


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("install", "restore"))
    parser.add_argument("game_folder", type=Path, help="folder containing StageTour.exe")
    args = parser.parse_args()
    try:
        import msvcrt
    except ImportError:
        parser.exit(1, "This patch supports Windows Steam installations.\n")

    root = args.game_folder.resolve()
    data = root / "StageTour_Data"
    if not (root / "StageTour.exe").is_file() or not data.is_dir():
        parser.exit(1, "Select the STAGE TOUR folder containing StageTour.exe.\n")

    backup = data / ".high-contrast-hopo-backup"
    try:
        backup.mkdir(exist_ok=True)
        with (backup / "lock").open("a+b") as lock:
            lock.seek(0)
            try:
                msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
            except OSError:
                raise ValueError("Another patch or restore is already running for this folder.") from None
            change_assets(data, backup, args.action == "install")
    except (OSError, ValueError) as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
