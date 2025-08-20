import { spawn, spawnSync } from 'node:child_process';
import { platform } from 'node:os';
import { existsSync } from 'node:fs';

const isWin = platform() === 'win32';
const TIMEOUT_MS = Number(process.env.PY_TIMEOUT_MS || 15000);
const MAX_BYTES = Number(process.env.PY_MAX_BYTES || 2 * 1024 * 1024);

function canRun(cmd, args) {
  try {
    const r = spawnSync(cmd, args, { windowsHide: true });
    return (r.status === 0 || r.status === 1) && !r.error;
  } catch {
    return false;
  }
}

function resolvePython() {
  const envPy = process.env.ACLI_PYTHON || process.env.PYTHON_EXE;
  if (envPy && existsSync(envPy)) return { cmd: envPy, pre: ['-I', '-u', '-S', '-B'] };

  const venv = process.env.VIRTUAL_ENV;
  if (venv) {
    const p = isWin ? `${venv}\\Scripts\\python.exe` : `${venv}/bin/python`;
    if (existsSync(p)) return { cmd: p, pre: ['-I', '-u', '-S', '-B'] };
  }

  if (isWin) {
    if (canRun('python', ['-V'])) return { cmd: 'python', pre: ['-I', '-u', '-S', '-B'] };
    if (canRun('py', ['-3', '-V'])) return { cmd: 'py', pre: ['-3', '-I', '-u', '-S', '-B'] };
    if (canRun('py', ['-V'])) return { cmd: 'py', pre: ['-I', '-u', '-S', '-B'] };
    return { cmd: 'python', pre: ['-I', '-u', '-S', '-B'] };
  } else {
    if (canRun('python3', ['-V'])) return { cmd: 'python3', pre: ['-I', '-u', '-S', '-B'] };
    if (canRun('python', ['-V'])) return { cmd: 'python', pre: ['-I', '-u', '-S', '-B'] };
    return { cmd: 'python3', pre: ['-I', '-u', '-S', '-B'] };
  }
}
const PY = resolvePython();

async function killTree(pid) {
  return new Promise((resolve) => {
    if (isWin) {
      spawn('taskkill', ['/PID', String(pid), '/T', '/F'], { windowsHide: true })
        .on('close', resolve)
        .on('error', resolve);
    } else {
      try { process.kill(-pid, 'SIGKILL'); } catch {}
      resolve();
    }
  });
}

function truncateBuf(buf) {
  if (buf.length <= MAX_BYTES) return buf;
  return buf.slice(0, MAX_BYTES) + `\n[[TRUNCATED at ${MAX_BYTES} bytes]]`;
}

async function main() {
  const args = process.argv.slice(2);
  if (!args.length) {
    console.error('Usage: node tools/run-python-safe.mjs <-c "code" | -m module | script.py> [args...]');
    process.exit(2);
  }

  let pyArgs;
  if (args[0] === '-c') {
    const code = args[1];
    if (!code) {
      console.error('Missing code for -c');
      process.exit(2);
    }
    pyArgs = [...PY.pre, '-c', code, ...args.slice(2)];
  } else if (args[0] === '-m') {
    const mod = args[1];
    if (!mod) {
      console.error('Missing module for -m');
      process.exit(2);
    }
    pyArgs = [...PY.pre, '-m', mod, ...args.slice(2)];
  } else {
    const [script, ...scriptArgs] = args;
    if (!script) {
      console.error('Missing script path');
      process.exit(2);
    }
    pyArgs = [...PY.pre, script, ...scriptArgs];
  }

  const child = spawn(PY.cmd, pyArgs, {
    detached: !isWin,
    windowsHide: true,
    stdio: ['ignore', 'pipe', 'pipe'],
    env: { ...process.env, PYTHONUTF8: '1', PYTHONWARNINGS: 'ignore' },
  });

  let stdout = '', stderr = '';
  child.stdout.setEncoding('utf8');
  child.stderr.setEncoding('utf8');
  child.stdout.on('data', c => { if (stdout.length <= MAX_BYTES) stdout += c; });
  child.stderr.on('data', c => { if (stderr.length <= MAX_BYTES) stderr += c; });

  const startedAt = Date.now();
  let timeoutHit = false;
  const timer = setTimeout(async () => {
    timeoutHit = true;
    await killTree(child.pid);
  }, TIMEOUT_MS);

  function finalize(status, code = null, signal = null) {
    clearTimeout(timer);
    process.stdout.write(JSON.stringify({
      status, exitCode: code, signal,
      timeoutMs: TIMEOUT_MS,
      durationMs: Date.now() - startedAt,
      stdout: truncateBuf(stdout),
      stderr: truncateBuf(stderr),
      python: PY.cmd,
    }));
    process.exit(status === 'ok' ? 0 : status === 'timeout' ? 124 : (code ?? 1));
  }

  child.on('error', async () => { await killTree(child.pid); finalize('error', 1, null); });
  child.on('close', (code, signal) => {
    if (timeoutHit) return finalize('timeout', null, signal);
    finalize(code === 0 ? 'ok' : 'error', code, signal);
  });
}

main().catch(e => { console.error('Runner crashed:', e); process.exit(1); });
