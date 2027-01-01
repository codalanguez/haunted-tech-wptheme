"""Exercise the real server transaction with disposable files. No SSH or network."""
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from publish import confirm

HERE = Path(__file__).resolve().parent
SLUG = 'haunted-tech-wptheme-main'


def tree(folder):
    return {p.relative_to(folder): p.read_bytes() for p in folder.rglob('*') if p.is_file()}


class Deployment(unittest.TestCase):
    def setUp(self):
        self.stage = Path(subprocess.check_output(['mktemp', '-d', '/tmp/ht-XXXXXXXXXX'],
                                                 text=True).strip())
        self.addCleanup(shutil.rmtree, self.stage)
        fixture = tempfile.TemporaryDirectory()
        self.addCleanup(fixture.cleanup)
        self.root = Path(fixture.name)
        self.theme = self.root / 'wp-content/themes' / SLUG
        self.theme.mkdir(parents=True)
        self.mu = self.root / 'wp-content/mu-plugins'
        self.mu.mkdir()
        (self.mu / 'neighbor.php').write_text('untouched')
        (self.theme / 'style.css').write_text('Theme Name: Haunted Tech\nVersion: 1')
        (self.theme / 'functions.php').write_text('<?php // previous')
        (self.theme / 'old.txt').write_text('restore me')
        (self.theme / '.env').write_text('local only')
        self.original = tree(self.theme)
        for name in ('site.php', 'remote.sh'):
            shutil.copy(HERE / name, self.stage)
        shutil.copy(HERE / 'fixture.php', self.root / 'wp-load.php')
        new = self.stage / 'new'
        for name in ['assets/main.js', 'theme.json', 'mu-plugins/coda-mcp-worker-guard.php',
                     'scripts/install-mcp-worker-guard.php', 'scripts/check-mcp-worker-guard.php',
                     'scripts/refresh-links-signup-cache.php', 'functions.php']:
            path = new / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text('<?php // fixture')
        (new / 'style.css').write_text('Theme Name: Haunted Tech\nVersion: 2')
        (new / 'added.txt').write_text('new')
        (new / 'scripts/check-mcp-worker-guard.php').write_text(
            "<?php echo 'MCP POST initialize status: 200';")
        self.command = ['bash', '-c', 'cd "$1" && HOME="$1" exec bash remote.sh "$2"', 'test',
                        str(self.stage), str(self.theme)]

    def tearDown(self):
        self.assertEqual(tree(self.mu), {Path('neighbor.php'): b'untouched'})
        self.assertEqual((self.theme / '.env').read_text(), 'local only')

    def restored(self):
        self.assertEqual(tree(self.theme), self.original)
        self.assertEqual((self.root / 'refreshed').read_text(), 'old')

    def test_success(self):
        confirm(self.command, ['true'])
        self.assertEqual(tree(self.theme), {**tree(self.stage / 'new'), Path('.env'): b'local only'})
        self.assertEqual((self.root / 'refreshed').read_text(), 'new')

    def test_wrong_site(self):
        (self.root / 'wrong').touch()
        with self.assertRaises(SystemExit):
            confirm(self.command, ['true'])
        self.assertFalse((self.stage / 'previous').exists())
        self.assertEqual(tree(self.theme), self.original)

    def test_smoke_failure(self):
        with self.assertRaises(SystemExit):
            confirm(self.command, ['false'])
        self.restored()

    def test_cache_failure(self):
        (self.root / 'fail-cache').touch()
        with self.assertRaises(SystemExit):
            confirm(self.command, ['true'])
        self.restored()

    def test_worker_failure(self):
        (self.stage / 'new/scripts/check-mcp-worker-guard.php').write_text('<?php exit(1);')
        with self.assertRaises(SystemExit):
            confirm(self.command, ['true'])
        self.restored()

    def test_runner_disconnect(self):
        self.assertNotEqual(subprocess.run(self.command, stdin=subprocess.DEVNULL).returncode, 0)
        self.restored()

    def test_missing_confirmation(self):
        script = self.stage / 'remote.sh'
        script.write_text(script.read_text().replace('read -rt 240', 'read -rt 1'))
        with subprocess.Popen(self.command, stdin=subprocess.PIPE) as process:
            self.assertNotEqual(process.wait(timeout=15), 0)
        self.restored()


if __name__ == '__main__':
    unittest.main(verbosity=2)
