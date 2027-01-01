"""Send an acceptance message only after the runner sees a healthy public site."""
import os
import re
import shlex
import subprocess
import tempfile
from pathlib import Path


def confirm(command, checks):
    accepted = False
    committed = False
    with subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          text=True, errors='replace') as server:
        for line in server.stdout:
            print(line, end='', flush=True)
            if line.strip() == 'HT_AWAITING_SMOKE':
                try:
                    passed = subprocess.run(checks, timeout=210).returncode == 0
                except subprocess.TimeoutExpired:
                    passed = False
                server.stdin.write('accept\n' if passed else 'reject\n')
                server.stdin.close()
                accepted = passed
            if line.strip() == 'HT_RELEASE_ACCEPTED':
                committed = True
        result = server.wait()
    if result != 0 or not accepted or not committed:
        raise SystemExit('Deployment failed. Check the server output for recovery status.')


def main():
    host, port, user, theme = (os.environ[k] for k in
                               ['SSH_HOST', 'SSH_PORT', 'SSH_USER', 'THEME_PATH'])
    if not (re.fullmatch(r'[A-Za-z0-9.-]+', host) and re.fullmatch(r'[0-9]+', port)
            and re.fullmatch(r'[A-Za-z0-9_-]+', user) and theme):
        raise SystemExit('Invalid deployment configuration')
    with tempfile.TemporaryDirectory() as tmp:
        key = Path(tmp) / 'key'
        key.write_text(os.environ.pop('SSH_PRIVATE_KEY').strip() + '\n')
        key.chmod(0o600)
        ssh = ['ssh', '-T', '-i', str(key), '-p', port, '-o', 'IdentitiesOnly=yes',
               '-o', 'BatchMode=yes', '-o', 'StrictHostKeyChecking=yes',
               '-o', 'ConnectTimeout=15', '-o', 'ServerAliveInterval=15']
        target = user + '@' + host
        stage = subprocess.check_output(ssh + [target, 'mktemp -d /tmp/ht-XXXXXXXXXX'],
                                        text=True).strip()
        if not re.fullmatch(r'/tmp/ht-[A-Za-z0-9]{10}', stage):
            raise SystemExit('Invalid staging directory')
        print('Private staging and recovery directory:', stage, flush=True)
        copy = ['rsync', '-az', '--chmod=D755,F644', '-e', shlex.join(ssh)]
        subprocess.run(copy + ['.github/deploy/site.php', '.github/deploy/remote.sh',
                               f'{target}:{stage}/'], check=True)
        subprocess.run(copy + ['--exclude=.git/', '--exclude=.github/', '--exclude=node_modules/',
                               '--exclude=.DS_Store', '--exclude=*.log', '--exclude=.env',
                               '--exclude=.env.*', './', f'{target}:{stage}/new/'], check=True)
        script = f'cd {stage} && exec bash remote.sh {shlex.quote(theme)}'
        confirm(ssh + [target, script], ['bash', '.github/deploy/smoke.sh'])
        subprocess.run(ssh + [target, f'rm -rf -- {stage}'], check=True)


if __name__ == '__main__':
    main()
