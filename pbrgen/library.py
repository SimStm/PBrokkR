"""The user's library folder and the app settings: where the web app keeps what the user makes.

    <library>/                       default <Documents>/PBrokkR; Preferences, or `pbrgen serve --library DIR`
      materials/<category>/<name>.json     a saved material: a preset (flat Params dict) with a "$material" note
      materials/<category>/<name>_source.<ext>   the input image it was made from (copied, so the file is portable)
      exports/<prefix>/              the default export folder
      layouts/<name>.json            window layouts saved by name
      thumbnails/...                 one PNG per saved material and per bundled example (rebuilt when stale)
      .cache/session/                images opened in the app;  .cache/exports/  what the last export wrote
      .cache/draft.json              the automatic draft of unsaved work (one; it names its image in session/)

The app folder (the repository or the installed program) keeps only the bundled presets, shown read-only as
"Examples". A material file never holds an absolute path. Standard library only; no image maths here.
"""
import json
import os
import re
import shutil
import sys
import time

APP_NAME = "PBrokkR"
MATERIALS_DIR, EXPORTS_DIR, LAYOUTS_DIR, THUMBS_DIR, CACHE_DIR = "materials", "exports", "layouts", "thumbnails", ".cache"
MATERIAL_FORMAT, MATERIAL_VERSION = "pbrgen-material", 1
LAYOUT_FORMAT, LAYOUT_VERSION = "pbrgen-layout", 1
DRAFT_FORMAT, DRAFT_VERSION = "pbrgen-draft", 1
# Offered in the save dialog; the user may type any other name (a category is just a sub-folder).
CATEGORY_SUGGESTIONS = ("rock", "ground", "sand", "bark", "wood", "foliage", "metal", "fabric", "water", "foam",
                        "procedural")
IMAGE_EXTENSIONS = (".png", ".jpg", ".jpeg", ".tga", ".tif", ".tiff", ".bmp", ".webp")
_BAD_CHARS = re.compile(r'[\x00-\x1f<>:"/\\|?*]')
_RESERVED = {"con", "prn", "aux", "nul", *(f"com{i}" for i in range(1, 10)), *(f"lpt{i}" for i in range(1, 10))}


class LibraryError(ValueError):
    """A bad name or path from the user. status is the HTTP status the server answers with."""

    def __init__(self, message, status=400):
        super().__init__(message)
        self.status = status


def is_abs(path):
    return isinstance(path, str) and (os.path.isabs(path) or path.startswith(("/", "\\"))
                                      or (len(path) > 1 and path[1] == ":"))


def posix(path):
    return os.path.abspath(path).replace("\\", "/")


def inside(path, folder):
    path, folder = os.path.abspath(path), os.path.abspath(folder)
    return os.path.normcase(path) == os.path.normcase(folder) or \
        os.path.normcase(path).startswith(os.path.normcase(folder).rstrip("\\/") + os.sep)


def documents_dir():
    """The user's Documents folder on this system (the home folder when there is none)."""
    home = os.path.expanduser("~")
    if sys.platform == "win32":
        try:  # the real location (it may be redirected, for example to OneDrive)
            import winreg
            key = r"Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders"
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, key) as handle:
                found = os.path.expandvars(str(winreg.QueryValueEx(handle, "Personal")[0]))
            if os.path.isdir(found):
                return found
        except (OSError, ImportError):
            pass
    elif sys.platform != "darwin":
        config = os.path.join(os.environ.get("XDG_CONFIG_HOME") or os.path.join(home, ".config"), "user-dirs.dirs")
        try:
            with open(config, encoding="utf-8") as fh:
                for line in fh:
                    if line.startswith("XDG_DOCUMENTS_DIR="):
                        found = line.split("=", 1)[1].strip().strip('"').replace("$HOME", home)
                        if os.path.isdir(found):
                            return found
        except OSError:
            pass
    documents = os.path.join(home, "Documents")
    return documents if os.path.isdir(documents) else home


def default_config_dir():
    """Where settings.json lives: PBROKKR_CONFIG_DIR, or the system's per-user configuration folder."""
    if os.environ.get("PBROKKR_CONFIG_DIR"):
        return os.environ["PBROKKR_CONFIG_DIR"]
    home = os.path.expanduser("~")
    if sys.platform == "win32":
        return os.path.join(os.environ.get("APPDATA") or os.path.join(home, "AppData", "Roaming"), APP_NAME)
    if sys.platform == "darwin":
        return os.path.join(home, "Library", "Application Support", APP_NAME)
    return os.path.join(os.environ.get("XDG_CONFIG_HOME") or os.path.join(home, ".config"), APP_NAME.lower())


def safe_name(raw, what="name", limit=60):
    """A file stem from what the user typed: no path or reserved characters, no reserved Windows names."""
    if not isinstance(raw, str):
        raise LibraryError(f"missing {what}")
    name = _BAD_CHARS.sub("", raw).strip().strip(".")[:limit].rstrip(". ")
    if not name or name.split(".")[0].lower() in _RESERVED:
        raise LibraryError(f"bad {what}: '{raw}'")
    return name


def write_atomic(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    temp = f"{path}.{os.getpid()}.tmp"
    with open(temp, "wb") as fh:
        fh.write(data)
    os.replace(temp, path)


def _json_bytes(data):
    return (json.dumps(data, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


class Library:
    """The library folder (fixed by --library or a test, else the saved setting, else <Documents>/PBrokkR)."""

    def __init__(self, fixed=None, config_dir=None):
        self.fixed = os.path.abspath(fixed) if fixed else None
        self.config_dir = os.path.abspath(config_dir) if config_dir else default_config_dir()
        self.settings = {}
        try:
            with open(self.settings_file, encoding="utf-8") as fh:
                data = json.load(fh)
            if isinstance(data, dict):
                self.settings = data
        except (OSError, ValueError):
            pass

    # ---- folders ---------------------------------------------------------------------------------------------

    @property
    def settings_file(self):
        return os.path.join(self.config_dir, "settings.json")

    @property
    def default_root(self):
        return os.path.join(documents_dir(), APP_NAME)

    @property
    def root(self):
        if self.fixed:
            return self.fixed
        saved = self.settings.get("library")
        return os.path.abspath(saved) if is_abs(saved) else self.default_root

    def path(self, *parts):
        return os.path.join(self.root, *parts)

    def set_root(self, path):
        """Changes the library folder (created if missing) and remembers it in settings.json."""
        if not is_abs(path):
            raise LibraryError("the library folder must be a full path")
        target = os.path.abspath(path)
        try:
            os.makedirs(target, exist_ok=True)
        except OSError as exc:
            raise LibraryError(f"cannot create the folder: {exc.strerror or exc}") from None
        self.fixed = None
        self.settings["library"] = posix(target)
        try:
            write_atomic(self.settings_file, _json_bytes(self.settings))
        except OSError as exc:
            raise LibraryError(f"cannot write the settings file: {exc.strerror or exc}", 500) from None
        return target

    def describe(self):
        return {"library": posix(self.root), "library_default": posix(self.default_root),
                "library_exists": os.path.isdir(self.root), "library_fixed": self.fixed is not None,
                "settings_file": posix(self.settings_file), "exports": posix(self.path(EXPORTS_DIR)),
                "folders": [MATERIALS_DIR, EXPORTS_DIR, LAYOUTS_DIR, THUMBS_DIR, CACHE_DIR]}

    # ---- other Forge apps the user pointed to ------------------------------------------------------------------

    @property
    def linked_apps(self):
        """{slug: folder or program} of the apps chosen by hand (Preferences, Forge apps)."""
        saved = self.settings.get("apps")
        return {str(k): v for k, v in saved.items() if isinstance(v, str) and v} if isinstance(saved, dict) else {}

    def link_app(self, slug, path):
        """Remembers where an app is; an empty path forgets it (the app is searched for again)."""
        apps = {k: v for k, v in self.linked_apps.items() if k != slug}
        if path:
            apps[slug] = posix(path)
        self.settings["apps"] = apps
        try:
            write_atomic(self.settings_file, _json_bytes(self.settings))
        except OSError as exc:
            raise LibraryError(f"cannot write the settings file: {exc.strerror or exc}", 500) from None

    # ---- the automatic draft: unsaved work, one at a time --------------------------------------------------------

    @property
    def draft_file(self):
        return self.path(CACHE_DIR, "draft.json")

    def draft(self, with_document=False):
        """{exists, saved, name, project}, plus `document` when asked; a broken or newer file counts as none."""
        try:
            with open(self.draft_file, encoding="utf-8") as fh:
                data = json.load(fh)
        except (OSError, ValueError):
            return {"exists": False}
        if not isinstance(data, dict) or data.get("format") != DRAFT_FORMAT or not isinstance(data.get("document"), dict) \
                or not isinstance(data.get("version"), int) or data["version"] > DRAFT_VERSION:
            return {"exists": False}
        keys = ("saved", "name", "project") + (("document",) if with_document else ())
        return {"exists": True, **{key: data.get(key) for key in keys}}

    def save_draft(self, document, name="", project=None):
        """Keeps the page's unsaved work (web/app.js, draftDocument). Not validated: it may be half-edited."""
        if not isinstance(document, dict) or not document:
            raise LibraryError("the draft must be a document")
        data = {"format": DRAFT_FORMAT, "version": DRAFT_VERSION, "saved": time.time(), "name": str(name or ""),
                "project": project or None, "document": document}
        try:
            write_atomic(self.draft_file, _json_bytes(data))
        except OSError as exc:
            raise LibraryError(f"cannot write the draft: {exc.strerror or exc}", 500) from None
        return self.draft()

    def clear_draft(self):
        try:
            os.remove(self.draft_file)
        except FileNotFoundError:
            pass
        except OSError as exc:
            raise LibraryError(f"cannot remove the draft: {exc.strerror or exc}", 500) from None
        return {"exists": False}

    # ---- materials -------------------------------------------------------------------------------------------

    def material_path(self, category, name):
        """<library>/materials/<category>/<name>.json ('' = no category)."""
        stem = safe_name(name, "material name")
        folder = self.path(MATERIALS_DIR, safe_name(category, "category", 40)) if (category or "").strip() \
            else self.path(MATERIALS_DIR)
        return os.path.join(folder, stem + ".json")

    def materials(self):
        """{root, exists, categories: [{name, materials: [{name, path, modified}]}], suggestions}. The category ''
        holds the files directly in materials/."""
        base = self.path(MATERIALS_DIR)

        def files(folder):
            out = []
            try:
                for entry in os.scandir(folder):
                    if entry.is_file() and entry.name.lower().endswith(".json") and not entry.name.startswith("."):
                        out.append({"name": entry.name[:-5], "path": posix(entry.path),
                                    "modified": entry.stat().st_mtime})
            except OSError:
                pass
            return sorted(out, key=lambda m: m["name"].lower())

        categories = []
        loose = files(base)
        if loose:
            categories.append({"name": "", "materials": loose})
        try:
            names = sorted((e.name for e in os.scandir(base) if e.is_dir() and not e.name.startswith(".")),
                           key=str.lower)
        except OSError:
            names = []
        categories += [{"name": name, "materials": files(os.path.join(base, name))} for name in names]
        return {"root": posix(self.root), "exists": os.path.isdir(self.root), "categories": categories,
                "suggestions": list(CATEGORY_SUGGESTIONS)}

    def save_material(self, path, params, source_path=None, overwrite=False):
        """Writes the material file `path` (anywhere on the computer): the parameters, a "$material" note and, when
        there is an input image, a copy of it beside the file (<name>_source.<ext>). Returns the note."""
        if not is_abs(path) or not path.lower().endswith(".json"):
            raise LibraryError("a material is saved as a full path ending in .json")
        path = os.path.abspath(path)
        if os.path.exists(path) and not overwrite:
            raise LibraryError(f"'{os.path.basename(path)}' already exists (save with overwrite)", 409)
        stem = os.path.basename(path)[:-5]
        note = {"format": MATERIAL_FORMAT, "version": MATERIAL_VERSION, "name": stem}
        try:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            if source_path:
                extension = os.path.splitext(source_path)[1].lower()
                note["source"] = f"{stem}_source{extension if extension in IMAGE_EXTENSIONS else '.png'}"
                target = os.path.join(os.path.dirname(path), note["source"])
                if os.path.normcase(os.path.abspath(source_path)) != os.path.normcase(target):
                    shutil.copyfile(source_path, target)
            write_atomic(path, _json_bytes({"$material": note} | params))
        except OSError as exc:
            raise LibraryError(f"cannot save the material: {exc.strerror or exc}", 500) from None
        return note

    @staticmethod
    def read_material(path):
        """(parameters without the "$..." notes, absolute path of the source image or None, the "$material" note)."""
        try:
            with open(path, encoding="utf-8") as fh:
                data = json.load(fh)
        except OSError as exc:
            raise LibraryError(f"cannot read {path}: {exc.strerror or exc}", 404) from None
        except ValueError as exc:
            raise LibraryError(f"{os.path.basename(path)} is not valid JSON: {exc}") from None
        if not isinstance(data, dict):
            raise LibraryError(f"{os.path.basename(path)} is not a material or a preset (a JSON object)")
        note = data.get("$material") if isinstance(data.get("$material"), dict) else {}
        if note.get("version", 1) > MATERIAL_VERSION:
            raise LibraryError(f"{os.path.basename(path)} was saved by a newer version")
        source = note.get("source")
        if isinstance(source, str) and source == os.path.basename(source):  # beside the file only, never a path
            source = os.path.join(os.path.dirname(os.path.abspath(path)), source)
            source = source if os.path.isfile(source) else None
        else:
            source = None
        return {k: v for k, v in data.items() if not str(k).startswith("$")}, source, note

    def thumb_path(self, material_path=None, example=None):
        """Where the thumbnail of a library material (or of a bundled example) is kept; None for a material saved
        outside the library (no stray files are written beside the user's own folders)."""
        if example:
            return self.path(THUMBS_DIR, "examples", safe_name(example) + ".png")
        base = self.path(MATERIALS_DIR)
        if not material_path or not inside(material_path, base):
            return None
        relative = os.path.relpath(os.path.abspath(material_path), base)
        return self.path(THUMBS_DIR, MATERIALS_DIR, relative[:-5] + ".png")

    # ---- layouts ---------------------------------------------------------------------------------------------

    def _layout_file(self, name):
        return self.path(LAYOUTS_DIR, safe_name(name, "layout name") + ".json")

    def layouts(self):
        folder = self.path(LAYOUTS_DIR)
        out = []
        try:
            names = sorted((n for n in os.listdir(folder) if n.lower().endswith(".json")), key=str.lower)
        except OSError:
            names = []
        for name in names:
            try:
                with open(os.path.join(folder, name), encoding="utf-8") as fh:
                    out.append({"name": name[:-5], "file": posix(os.path.join(folder, name)), "data": json.load(fh)})
            except (OSError, ValueError):
                continue  # unreadable files are skipped, not an error
        return {"dir": posix(folder), "layouts": out}

    def save_layout(self, name, document):
        if not isinstance(document, dict):
            raise LibraryError("layout must be a JSON object")
        path = self._layout_file(name)
        created = not os.path.exists(path)
        try:
            write_atomic(path, _json_bytes(document))
        except OSError as exc:
            raise LibraryError(f"cannot write the layout: {exc.strerror or exc}", 500) from None
        return {"name": os.path.basename(path)[:-5], "file": posix(path), "created": created}

    def delete_layout(self, name):
        path = self._layout_file(name)
        if not os.path.isfile(path):
            raise LibraryError("no such layout", 404)
        os.remove(path)
        return {"ok": True, "name": os.path.basename(path)[:-5]}

    def rename_layout(self, name, to):
        source, target = self._layout_file(name), self._layout_file(to)
        if not os.path.isfile(source):
            raise LibraryError("no such layout", 404)
        if os.path.normcase(source) != os.path.normcase(target) and os.path.exists(target):
            raise LibraryError("a layout with that name already exists", 409)
        try:
            with open(source, encoding="utf-8") as fh:
                data = json.load(fh)
            if isinstance(data, dict):
                data["name"] = os.path.basename(target)[:-5]
                write_atomic(source, _json_bytes(data))
            os.replace(source, target)
        except (OSError, ValueError) as exc:
            raise LibraryError(f"cannot rename the layout: {exc}", 500) from None
        return {"ok": True, "name": os.path.basename(target)[:-5], "from": os.path.basename(source)[:-5]}

    @staticmethod
    def export_layout(path, document):
        """Writes a layout document to a .json file anywhere on the computer (the file dialog's "export")."""
        if not is_abs(path) or not path.lower().endswith(".json") or not isinstance(document, dict):
            raise LibraryError("a layout is exported as a JSON object to a full path ending in .json")
        try:
            write_atomic(os.path.abspath(path), _json_bytes(document))
        except OSError as exc:
            raise LibraryError(f"cannot write the layout: {exc.strerror or exc}", 500) from None
        return {"file": posix(path)}

    @staticmethod
    def import_layout(path):
        """Reads a layout file picked anywhere on the computer; the editor validates what is inside."""
        if not is_abs(path) or not path.lower().endswith(".json"):
            raise LibraryError("path must be the full path of a .json file")
        try:
            if os.path.getsize(path) > 1024 * 1024:
                raise LibraryError("this file is too large to be a layout")
            with open(path, encoding="utf-8") as fh:
                return {"file": posix(path), "data": json.load(fh)}
        except OSError as exc:
            raise LibraryError(f"cannot read {path}: {exc.strerror or exc}", 404) from None
        except ValueError as exc:
            raise LibraryError(f"{os.path.basename(path)} is not valid JSON: {exc}") from None

    # ---- file dialogs ----------------------------------------------------------------------------------------

    def places(self, examples=None):
        """Shortcuts for the file dialogs: the library, the usual user folders, the examples and the drives."""
        home = os.path.expanduser("~")
        out = [{"id": "library", "path": posix(self.root)}]
        for place, folder in (("documents", documents_dir()), ("desktop", os.path.join(home, "Desktop")),
                              ("downloads", os.path.join(home, "Downloads")), ("pictures", os.path.join(home, "Pictures")),
                              ("home", home)):
            if os.path.isdir(folder) and all(item["path"] != posix(folder) for item in out):
                out.append({"id": place, "path": posix(folder)})
        if examples and os.path.isdir(examples):
            out.append({"id": "examples", "path": posix(examples)})
        if sys.platform == "win32":
            out += [{"id": "drive", "path": f"{letter}:/", "label": f"{letter}:"}
                    for letter in "ABCDEFGHIJKLMNOPQRSTUVWXYZ" if os.path.exists(f"{letter}:\\")]
        else:
            out.append({"id": "drive", "path": "/", "label": "/"})
        return out

    def browse(self, folder="", extensions=(), examples=None):
        """One folder of this computer for the open / save / choose-folder dialogs: its sub-folders and the files
        ending in `extensions`. A folder that does not exist yet answers its nearest existing parent."""
        if folder and not is_abs(folder):
            raise LibraryError("dir must be a full path")
        wanted = os.path.abspath(folder) if folder else self.root
        current = wanted
        while not os.path.isdir(current):
            parent = os.path.dirname(current)
            if parent == current:
                current = os.path.expanduser("~")
                break
            current = parent
        extensions = tuple(e.strip().lower() for e in extensions if e.strip())
        folders, files = [], []
        try:
            with os.scandir(current) as entries:
                for entry in entries:
                    if entry.name.startswith((".", "$")):
                        continue
                    try:
                        if entry.is_dir():
                            folders.append(entry.name)
                        elif extensions and entry.name.lower().endswith(extensions):
                            info = entry.stat()
                            files.append({"name": entry.name, "modified": info.st_mtime, "bytes": info.st_size})
                    except OSError:
                        continue
        except OSError as exc:
            raise LibraryError(f"cannot read this folder: {exc.strerror or exc}", 403) from None
        parent = os.path.dirname(current)
        return {"dir": posix(current), "parent": posix(parent) if parent != current else None,
                "missing": posix(wanted) if os.path.normcase(current) != os.path.normcase(wanted) else None,
                "dirs": sorted(folders, key=str.lower), "files": sorted(files, key=lambda f: f["name"].lower()),
                "places": self.places(examples)}
