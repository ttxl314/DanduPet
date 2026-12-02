#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
dandu-pet-app — 柳丁 Dandu 桌面宠物 (Python + tkinter + Pillow)

透明、置顶、可拖动、右键菜单、开机自启，可扩展（pets/ 下按 pet.json 格式加新宠物）。
"""
import os
import sys
import json
import tkinter as tk
from tkinter import Menu, messagebox
from PIL import Image, ImageTk, ImageGrab, ImageOps

__version__ = '1.0.1'
APP_NAME = 'DanduPet'

# 兼容 PyInstaller 打包：打包后 __file__ 在临时解压目录，用 sys.executable 定位真正的 exe
if getattr(sys, 'frozen', False):
    APP_DIR = os.path.dirname(sys.executable)      # exe 所在目录（写设置/相对 pets 用）
    DATA_DIR = getattr(sys, '_MEIPASS', APP_DIR)   # onefile 解压数据目录（pets 在这里）
else:
    APP_DIR = os.path.dirname(os.path.abspath(__file__))
    DATA_DIR = APP_DIR
BASE = APP_DIR
PETS_DIR = os.path.join(DATA_DIR, 'pets')
# 打包后允许在 exe 旁边放一个 pets/ 来覆盖/扩展内置宠物
_ext_pets = os.path.join(APP_DIR, 'pets')
if os.path.isdir(_ext_pets):
    PETS_DIR = _ext_pets
SETTINGS_FILE = os.path.join(APP_DIR, 'pet-settings.json')
TRANSPARENT = '#ff00ff'          # magenta -> transparent (Windows)
MENU_OPEN = False                # guard so right-click menu doesn't double-trigger

# 尺寸预设（scale 倍率），从小到大
SIZE_PRESETS = [
    ('微', 0.5),
    ('小', 0.65),
    ('中', 0.85),
    ('大', 1.05),
    ('特大', 1.25),
]

# ---------------- pets / settings ----------------

def scan_pets():
    out = []
    if not os.path.isdir(PETS_DIR):
        return out
    for name in os.listdir(PETS_DIR):
        d = os.path.join(PETS_DIR, name)
        pj = os.path.join(d, 'pet.json')
        if os.path.isdir(d) and os.path.isfile(pj):
            try:
                with open(pj, 'r', encoding='utf-8') as f:
                    cfg = json.load(f)
                cfg['dir'] = d
                cfg['spritesheet'] = os.path.join(d, cfg.get('spritesheetPath', 'spritesheet.webp'))
                out.append(cfg)
            except Exception as e:
                print('pet.json 解析失败:', name, e)
    return out


def load_settings():
    try:
        with open(SETTINGS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return {}


def save_settings(s):
    try:
        with open(SETTINGS_FILE, 'w', encoding='utf-8') as f:
            json.dump(s, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print('保存设置失败', e)


def startup_dir():
    appdata = os.environ.get('APPDATA', '')
    return os.path.join(appdata, 'Microsoft', 'Windows', 'Start Menu', 'Programs', 'Startup')


def startup_lnk_path():
    return os.path.join(startup_dir(), 'DanduPet.lnk')


def startup_vbs_path():
    return os.path.join(startup_dir(), 'DanduPet.vbs')


def launch_command():
    # 打包后：直接启动 exe 本身；开发时：用 pythonw + pet.pyw
    if getattr(sys, 'frozen', False):
        return sys.executable, ''
    py = sys.executable
    win = os.path.join(os.path.dirname(py), 'pythonw.exe')
    if os.path.exists(win):
        py = win
    script = os.path.abspath(os.path.join(BASE, 'pet.pyw'))
    return py, script


def registry_run_exists():
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r'Software\Microsoft\Windows\CurrentVersion\Run') as k:
            winreg.QueryValueEx(k, 'DanduPet')
            return True
    except Exception:
        return False


def is_autostart():
    return (os.path.exists(startup_lnk_path())
            or os.path.exists(startup_vbs_path())
            or registry_run_exists())


def _psq(s):
    # 生成 PowerShell 单引号字符串（路径安全）
    return "'" + str(s).replace("'", "''") + "'"


def write_startup_lnk():
    import subprocess
    py, script = launch_command()
    args = ''
    if script:
        args = '"%s"' % script
    lnk = startup_lnk_path()
    wd = os.path.dirname(py) if os.path.dirname(py) else os.getcwd()
    os.makedirs(startup_dir(), exist_ok=True)
    ps = (
        '$ws = New-Object -ComObject WScript.Shell; '
        '$s = $ws.CreateShortcut(' + _psq(lnk) + '); '
        '$s.TargetPath = ' + _psq(py) + '; '
        '$s.Arguments = ' + _psq(args) + '; '
        '$s.WorkingDirectory = ' + _psq(wd) + '; '
        '$s.Save()'
    )
    subprocess.run(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-Command', ps],
                   check=True, capture_output=True)
    return lnk


def set_autostart(enabled):
    # 用「启动文件夹」里的 .lnk 实现自启（比 .vbs 可靠；UTF-16 存路径，中文不乱码）
    if enabled:
        try:
            write_startup_lnk()
            # 清理旧 .vbs / 注册表，避免重复或旧路径残留
            p = startup_vbs_path()
            if os.path.exists(p):
                try:
                    os.remove(p)
                except Exception:
                    pass
            try:
                import winreg
                with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r'Software\Microsoft\Windows\CurrentVersion\Run', 0, winreg.KEY_SET_VALUE) as k:
                    winreg.DeleteValue(k, 'DanduPet')
            except Exception:
                pass
            return True
        except Exception as e:
            print('设置自启失败', e)
            return False
    else:
        ok = True
        for p in (startup_lnk_path(), startup_vbs_path()):
            if os.path.exists(p):
                try:
                    os.remove(p)
                except Exception as e:
                    print('取消自启失败', e)
                    ok = False
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r'Software\Microsoft\Windows\CurrentVersion\Run', 0, winreg.KEY_SET_VALUE) as k:
                winreg.DeleteValue(k, 'DanduPet')
        except Exception:
            pass
        return ok


# ---------------- the pet window ----------------

def work_area():
    """主屏「工作区」（排除任务栏）的像素矩形，坐标系与 Tk 的 winfo_screen* 一致。

    进程与 Tk 共享同一个 DPI 感知级别，所以 ctypes 拿到的工作区和 Tk 的坐标能直接混用。
    取不到时返回 None，调用方退回整屏尺寸。
    """
    try:
        import ctypes
        from ctypes import wintypes
        rect = wintypes.RECT()
        SPI_GETWORKAREA = 0x0030
        ok = ctypes.windll.user32.SystemParametersInfoW(
            SPI_GETWORKAREA, 0, ctypes.byref(rect), 0)
        if ok and rect.right > rect.left and rect.bottom > rect.top:
            return rect.left, rect.top, rect.right, rect.bottom
    except Exception:
        pass
    return None


class DanduPet:
    BUBBLE_SPACE = 120
    PAD = 12

    def __init__(self, root):
        self.root = root
        self.settings = load_settings()
        self.pets = scan_pets()
        self.pet = self.pick_pet(self.settings.get('selectedPetId'))
        self.anims = {}          # name -> list[PhotoImage]
        self.flips = {}          # name -> list[PhotoImage] (mirrored for movement)
        self.fps = {}            # name -> int
        self.anim_name = None
        self._frames = []
        self._mirrored = False
        self._walking = False
        self._press_on_pet = False
        self.photo = None
        self.frame_index = 0
        self.frame_ms = 125
        self._timer = None
        self._press = None
        self._last = None
        self._win_xy = None
        self._moved = False

        root.overrideredirect(True)
        root.attributes('-topmost', True)
        root.configure(bg=TRANSPARENT)
        try:
            root.attributes('-transparentcolor', TRANSPARENT)
        except tk.TclError:
            pass
        root.attributes('-toolwindow', True)

        self.cfg = self.pet.get('frame', {}) if self.pet else {}
        self.frame_w = self.cfg.get('width', 192)
        self.frame_h = self.cfg.get('height', 208)
        self.cols = self.cfg.get('cols', 8)
        self.rows = self.cfg.get('rows', 11)
        self.scale = self.settings.get('scale') or (self.pet.get('scale', 0.85) if self.pet else 0.85)
        self.bw = max(64, int(self.frame_w * self.scale))
        self.bh = max(64, int(self.frame_h * self.scale))

        win_w = max(240, self.bw + self.PAD * 2)
        win_h = self.bh + self.BUBBLE_SPACE
        root.geometry('%dx%d' % (win_w, win_h))
        self.win_w, self.win_h = win_w, win_h

        # pet image label
        self.pet_label = tk.Label(root, bd=0, bg=TRANSPARENT, cursor='fleur')
        self.pet_label.place(x=win_w // 2, y=win_h - self.bh // 2 - 4, anchor='center')

        # info bubble
        self.bubble = tk.Frame(root, bg='#1f1f28', bd=0)
        self.name_lbl = tk.Label(self.bubble, text='', font=('Microsoft YaHei UI', 11, 'bold'),
                                 fg='#ffb25e', bg='#1f1f28')
        self.name_lbl.pack(anchor='w', padx=10, pady=(8, 0))
        self.desc_lbl = tk.Label(self.bubble, text='', font=('Microsoft YaHei UI', 9),
                                 fg='#cfd4dd', bg='#1f1f28', wraplength=220, justify='left')
        self.desc_lbl.pack(anchor='w', padx=10, pady=(0, 8))
        self.bubble_y = win_h - self.bh - 12
        self.bubble.place(x=win_w // 2, y=self.bubble_y, anchor='s')
        self.bubble.place_forget()

        # menu
        self.menu = Menu(root, tearoff=0)
        self.rebuild_menu()

        # load & animate
        self.load_animations()
        self.bind_events()
        self.set_anim('idle' if 'idle' in self.anims else next(iter(self.anims), None))

        # place bottom-right
        self.place_default()

    # ---- helpers ----
    def pick_pet(self, pid):
        for p in self.pets:
            if p.get('id') == pid:
                return p
        return self.pets[0] if self.pets else None

    def place_default(self):
        # 默认落在主屏右下角；按「工作区」算，避免窗口底部被任务栏压住
        try:
            sw = self.root.winfo_screenwidth()
            sh = self.root.winfo_screenheight()
            area = work_area()
            right, bottom = (area[2], area[3]) if area else (sw, sh)
            x = right - self.win_w - 60
            y = bottom - self.win_h - 40
            x = max(0, min(x, max(0, sw - self.win_w)))
            y = max(0, min(y, max(0, sh - self.win_h)))
            self.root.geometry('+%d+%d' % (x, y))
        except Exception:
            pass

    def load_animations(self):
        self.anims = {}
        self.flips = {}
        self.fps = {}
        if not self.pet:
            return
        anims = self.pet.get('animations') or {}
        try:
            sheet = Image.open(self.pet['spritesheet']).convert('RGBA')
        except Exception as e:
            print('打开精灵图失败', e)
            return
        for name, a in anims.items():
            row = a.get('row', 0)
            start = a.get('startCol', 0)
            count = a.get('count', self.cols)
            fps = a.get('fps', 8)
            frames = []
            for i in range(count):
                col = start + i
                box = (col * self.frame_w, row * self.frame_h,
                       col * self.frame_w + self.frame_w, row * self.frame_h + self.frame_h)
                try:
                    crop = sheet.crop(box).convert('RGBA')
                    crop = crop.resize((self.bw, self.bh), Image.LANCZOS)
                    alpha = crop.getchannel('A')
                    alpha = alpha.point(lambda a: 255 if a > 130 else 0)
                    crop.putalpha(alpha)
                    frames.append(crop)
                except Exception:
                    continue
            self.anims[name] = [ImageTk.PhotoImage(f) for f in frames]
            self.flips[name] = [ImageTk.PhotoImage(ImageOps.mirror(f)) for f in frames]
            self.fps[name] = fps

    def animate(self):
        if self._timer is not None:
            self.root.after_cancel(self._timer)
        # Read self._frames on EVERY tick (don't capture it once) so a mirror
        # swap during a drag takes effect immediately instead of being
        # overwritten by the still-running loop.
        def step():
            frames = self._frames
            if not frames:
                self._timer = None
                return
            self.frame_index = (self.frame_index + 1) % len(frames)
            self.photo = frames[self.frame_index]
            self.pet_label.configure(image=self.photo)
            self._timer = self.root.after(self.frame_ms, step)
        if self._frames:
            self.photo = self._frames[0]
            self.pet_label.configure(image=self.photo)
        self._timer = self.root.after(self.frame_ms, step)

    def set_anim(self, name, mirrored=False):
        if name not in self.anims:
            if not self.anims:
                return
            name = next(iter(self.anims))
        self.anim_name = name
        self._mirrored = mirrored
        self._frames = (self.flips.get(name) if mirrored else self.anims.get(name)) or []
        self.frame_ms = max(1, int(1000 / self.fps.get(name, 8)))
        self.frame_index = 0
        self.animate()

    def _swap_mirror(self, name, mirrored):
        if mirrored == self._mirrored or name not in self.anims:
            return
        self._mirrored = mirrored
        self._frames = (self.flips.get(name) if mirrored else self.anims.get(name)) or []
        if self._frames:
            self.frame_index = self.frame_index % len(self._frames)
            self.photo = self._frames[self.frame_index]
            self.pet_label.configure(image=self.photo)

    def toggle_bubble(self, event=None):
        if self.pet is None:
            return
        if self.bubble.winfo_manager():
            self.bubble.place_forget()
        else:
            self.name_lbl.config(text=self.pet.get('displayName', self.pet.get('id', '宠物')))
            self.desc_lbl.config(text=self.pet.get('description', ''))
            self.bubble.place(x=self.win_w // 2, y=self.bubble_y, anchor='s')
            self.bubble.lift()

    # ---- drag + click ----
    def bind_events(self):
        # Bind on the toplevel so dragging works anywhere in the window
        # (children, incl. the pet label, propagate events up here).
        self.root.bind('<ButtonPress-1>', self._on_press)
        self.root.bind('<B1-Motion>', self._on_drag)
        self.root.bind('<ButtonRelease-1>', self._on_release)
        self.root.bind('<Button-3>', self._on_menu)

    def _on_press(self, e):
        self._press = (e.x_root, e.y_root)
        self._last = (e.x_root, e.y_root)
        self._win_xy = (self.root.winfo_x(), self.root.winfo_y())
        self._moved = False
        self._press_on_pet = (e.widget is self.pet_label)

    def _on_drag(self, e):
        if self._press is None:
            return
        dx = e.x_root - self._press[0]
        dy = e.y_root - self._press[1]
        if abs(dx) + abs(dy) > 4:
            self._moved = True
        self.root.geometry('+%d+%d' % (self._win_xy[0] + dx, self._win_xy[1] + dy))
        # Direction from the movement since the PREVIOUS mouse position, not
        # since the press — so it flips live as you change drag direction.
        mx = e.x_root - self._last[0]
        self._last = (e.x_root, e.y_root)
        if self._moved and 'walk' in self.anims:
            if not self._walking:
                self.set_anim('walk', mirrored=(mx < 0))
                self._walking = True
            elif abs(mx) >= 1:
                self._swap_mirror('walk', mirrored=(mx < 0))

    def _on_release(self, e):
        if self._press is not None:
            if not self._moved and self._press_on_pet:
                self.toggle_bubble()
            self._walking = False
            if 'idle' in self.anims:
                self.set_anim('idle')

    def _on_menu(self, e):
        try:
            self.menu.tk_popup(e.x_root, e.y_root)
        finally:
            self.menu.grab_release()

    def rebuild_menu(self):
        self.menu.delete(0, 'end')
        if self.pets:
            sub = Menu(self.menu, tearoff=0)
            for p in self.pets:
                sub.add_radiobutton(label=p.get('displayName', p.get('id', '?')),
                                    command=lambda pid=p.get('id'): self.select_pet(pid))
            self.menu.add_cascade(label='选择宠物', menu=sub)
        # 尺寸：从小到大
        size_sub = Menu(self.menu, tearoff=0)
        self.size_var = tk.DoubleVar(value=self.scale)
        for _label, _val in SIZE_PRESETS:
            size_sub.add_radiobutton(label=_label, value=_val,
                                     variable=self.size_var,
                                     command=lambda v=_val: self.apply_size(v))
        self.menu.add_cascade(label='尺寸', menu=size_sub)
        self.menu.add_separator()
        self.autostart_var = tk.BooleanVar(value=is_autostart())
        self.menu.add_checkbutton(label='开机自启', variable=self.autostart_var,
                                  command=self._toggle_autostart)
        self.menu.add_separator()
        self.menu.add_command(label='关于 DanduPet v%s' % __version__, command=self.show_about)
        self.menu.add_command(label='退出', command=self.root.destroy)

    def show_about(self):
        pet = self.pet.get('displayName', '?') if self.pet else '?'
        text = (
            'Dandu 柳丁 桌面宠物  v{v}\n'
            '纯 Python + tkinter + Pillow 实现，MIT License 开源。\n'
            '当前宠物：{pet}\n'
            '用法：拖动移动 / 单击展开介绍 / 右键菜单\n'
            '\n'
            '----------------------------------------\n'
            '\n'
            'Dandu desktop pet  v{v}\n'
            'Built with plain Python + tkinter + Pillow. Open source under the MIT License.\n'
            'Current pet: {pet}\n'
            'Drag to move, click for the info bubble, right-click for the menu.'
        ).format(v=__version__, pet=pet)
        messagebox.showinfo('DanduPet v%s' % __version__, text, parent=self.root)

    def _toggle_autostart(self):
        ok = set_autostart(self.autostart_var.get())
        if not ok:
            self.autostart_var.set(is_autostart())

    def select_pet(self, pid):
        self.pet = self.pick_pet(pid)
        if self.pet:
            self.settings['selectedPetId'] = self.pet.get('id')
            save_settings(self.settings)
            self.load_cfg_from_pet()
            self.load_animations()
            self.resize_window()
            self.set_anim('idle' if 'idle' in self.anims else next(iter(self.anims), None))

    def load_cfg_from_pet(self):
        cfg = self.pet.get('frame', {})
        self.frame_w = cfg.get('width', 192)
        self.frame_h = cfg.get('height', 208)
        self.cols = cfg.get('cols', 8)
        self.rows = cfg.get('rows', 11)
        # self.scale is preserved from the chosen size / settings (see apply_size)
        self.bw = max(64, int(self.frame_w * self.scale))
        self.bh = max(64, int(self.frame_h * self.scale))

    def apply_size(self, scale):
        self.scale = scale
        self.settings['scale'] = scale
        save_settings(self.settings)
        self.load_cfg_from_pet()
        self.load_animations()
        self.resize_window()
        self.set_anim('idle' if 'idle' in self.anims else next(iter(self.anims), None))

    def resize_window(self):
        self.win_w = max(240, self.bw + self.PAD * 2)
        self.win_h = self.bh + self.BUBBLE_SPACE
        x, y = self.root.winfo_x(), self.root.winfo_y()
        self.root.geometry('%dx%d+%d+%d' % (self.win_w, self.win_h, x, y))
        self.bubble_y = self.win_h - self.bh - 12
        self.pet_label.place(x=self.win_w // 2, y=self.win_h - self.bh // 2 - 4, anchor='center')

    def maybe_capture(self):
        if not os.environ.get('PET_CAPTURE'):
            return
        def run():
            self.root.update_idletasks()
            self.root.update()
            self.root.lift()
            self.root.attributes('-topmost', True)
            self.root.update()
            x = self.root.winfo_rootx()
            y = self.root.winfo_rooty()
            w = self.root.winfo_width()
            h = self.root.winfo_height()
            try:
                img = ImageGrab.grab(bbox=(x, y, x + w, y + h))
                out = os.path.join(BASE, 'capture.png')
                img.save(out)
                print('CAPTURE_SAVED', out)
            except Exception as e:
                print('CAPTURE_FAIL', e)
            self.root.after(300, self.root.destroy)
        self.root.after(800, run)


def main():
    args = sys.argv[1:]
    if '--version' in args or '-v' in args:
        print('%s %s' % (APP_NAME, __version__))
        return
    if '--autostart' in args:
        i = args.index('--autostart')
        val = (args[i + 1] if i + 1 < len(args) else 'on').lower()
        enabled = val in ('on', 'true', '1', 'yes')
        ok = set_autostart(enabled)
        if enabled:
            print('开机自启:', '已开启' if ok else '失败 (可能需要以普通管理员身份运行或检查注册表权限)')
        else:
            print('开机自启:', '已关闭')
        return
    root = tk.Tk()
    app = DanduPet(root)
    # 自愈：若已开启自启，则把自启刷新为当前路径
    # （exe / pet.pyw 被移动后，只要运行一次，下次开机就能正确自启）
    if is_autostart():
        try:
            set_autostart(True)
        except Exception:
            pass
    if os.environ.get('PET_CAPTURE'):
        app.maybe_capture()
    root.mainloop()


if __name__ == '__main__':
    main()
