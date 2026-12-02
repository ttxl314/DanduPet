# -*- coding: utf-8 -*-
"""素材 / 清单一致性检查，只用标准库 unittest，CI 和本地都跑同一套。

    python -m unittest discover -s tests -v

覆盖：pet.json 必填字段、精灵图网格与 frame 是否对得上、动画是否越界、
图标是否存在、版本号是否三处一致、主程序能否正常 import 并扫到宠物。
"""
import importlib.machinery
import importlib.util
import json
import os
import re
import sys
import unittest

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PETS_DIR = os.path.join(ROOT, 'pets')
DANDU_DIR = os.path.join(PETS_DIR, 'dandu')
SPRITE = os.path.join(DANDU_DIR, 'spritesheet.webp')


class PetManifestTest(unittest.TestCase):
    """pets/dandu/pet.json 必须和精灵图自洽。"""

    @classmethod
    def setUpClass(cls):
        with open(os.path.join(DANDU_DIR, 'pet.json'), encoding='utf-8') as f:
            cls.cfg = json.load(f)

    def test_required_fields(self):
        for key in ('id', 'displayName', 'description', 'frame', 'animations'):
            self.assertIn(key, self.cfg)
        self.assertEqual(self.cfg['id'], os.path.basename(DANDU_DIR))

    def test_frame_grid_matches_sheet(self):
        with Image.open(SPRITE) as sheet:
            width, height = sheet.size
        frame = self.cfg['frame']
        self.assertEqual(width, frame['width'] * frame['cols'])
        self.assertEqual(height, frame['height'] * frame['rows'])

    def test_sheet_has_transparency(self):
        with Image.open(SPRITE) as sheet:
            rgba = sheet.convert('RGBA')
        alpha_min, alpha_max = rgba.getchannel('A').getextrema()
        self.assertEqual(alpha_min, 0, '精灵图没有全透明像素，抠图会露出洋红底')
        self.assertEqual(alpha_max, 255)

    def test_animations_inside_grid(self):
        frame = self.cfg['frame']
        self.assertIn('idle', self.cfg['animations'], '缺少 idle 动画')
        for name, anim in self.cfg['animations'].items():
            with self.subTest(anim=name):
                self.assertGreaterEqual(anim.get('row', 0), 0)
                self.assertLess(anim['row'], frame['rows'])
                self.assertGreater(anim.get('count', 0), 0)
                start = anim.get('startCol', 0)
                self.assertLessEqual(start + anim['count'], frame['cols'],
                                     '%s 帧数超出网格宽度' % name)
                self.assertGreater(anim.get('fps', 8), 0)

    def test_every_pet_dir_has_manifest(self):
        for name in sorted(os.listdir(PETS_DIR)):
            path = os.path.join(PETS_DIR, name)
            if os.path.isdir(path):
                self.assertTrue(os.path.isfile(os.path.join(path, 'pet.json')),
                                '%s 缺 pet.json' % name)


class RepoFilesTest(unittest.TestCase):
    def test_icon_exists(self):
        self.assertTrue(os.path.isfile(os.path.join(ROOT, 'assets', 'icon.ico')),
                        'assets/icon.ico 不存在，打包会失败（跑 tools/make_assets.py）')

    def test_version_consistent(self):
        with open(os.path.join(ROOT, 'pet.pyw'), encoding='utf-8') as f:
            src = f.read()
        found = re.search(r"^__version__\s*=\s*'([0-9]+\.[0-9]+\.[0-9]+)'", src, re.M)
        self.assertIsNotNone(found, 'pet.pyw 里找不到 __version__')
        version = found.group(1)
        with open(os.path.join(ROOT, 'version_info.txt'), encoding='utf-8') as f:
            info = f.read()
        self.assertIn("FileVersion', '%s'" % version, info)
        self.assertIn("ProductVersion', '%s'" % version, info)


def load_pet_module():
    loader = importlib.machinery.SourceFileLoader('dandu_pet', os.path.join(ROOT, 'pet.pyw'))
    spec = importlib.util.spec_from_loader('dandu_pet', loader)
    module = importlib.util.module_from_spec(spec)
    # 别在仓库根目录留 __pycache__（.pyw 没有常规导入路径，会被 SourceFileLoader 写出来）
    previous = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    try:
        loader.exec_module(module)
    finally:
        sys.dont_write_bytecode = previous
    return module


class ModuleSmokeTest(unittest.TestCase):
    def test_module_loads_and_scans_pets(self):
        try:
            import tkinter  # noqa: F401
        except Exception as exc:                        # 无 tkinter 的环境下跳过
            self.skipTest('没有 tkinter: %s' % exc)
        module = load_pet_module()

        self.assertTrue(module.__version__)
        pets = module.scan_pets()
        self.assertTrue(pets, 'scan_pets() 没扫到任何宠物')
        self.assertEqual(pets[0]['id'], 'dandu')
        self.assertTrue(os.path.isfile(pets[0]['spritesheet']))
        self.assertIsNotNone(module.work_area())


class WindowSmokeTest(unittest.TestCase):
    """真把一个（隐藏的）窗口建出来：动画帧能加载、气泡能开关、关于不炸。"""

    def test_popup_and_about(self):
        try:
            import tkinter as tk
            root = tk.Tk()
        except Exception as exc:                        # 无显示环境（CI 无头）下跳过
            self.skipTest('无法创建 Tk 窗口: %s' % exc)

        try:
            root.withdraw()
            module = load_pet_module()
            shown = []
            module.messagebox = type('FakeBox', (), {
                'showinfo': staticmethod(lambda *a, **k: shown.append(a)),
            })
            app = module.DanduPet(root)
            self.assertTrue(app.anims.get('idle'), 'idle 动画没加载出来')
            app.toggle_bubble()                          # 展开
            app.toggle_bubble()                          # 收起
            app.show_about()
            self.assertTrue(shown, 'show_about() 没有弹出对话框')
        finally:
            root.destroy()


if __name__ == '__main__':
    unittest.main(verbosity=2)
