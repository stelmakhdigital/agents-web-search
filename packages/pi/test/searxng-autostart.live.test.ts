// Live check (opt-in, never in CI): stops the real local SearXNG service and
// verifies the real autostart brings it back (systemd on Linux, launchd on
// macOS).
//   LIVE_AUTOSTART=1 npx vitest run test/searxng-autostart.live.test.ts
// Endpoint is read the same way the running adapter reads it: an instance on
// a non-default port (providers.searxng.endpoint in web-search.json) would
// otherwise be probed on 8080 and the check would fail while the service is
// healthy.
import { describe, expect, it } from 'vitest'
import { execFileSync } from 'node:child_process'
import { getAgentDir } from '@earendil-works/pi-coding-agent'
import { loadPiConfig } from '../src/config.ts'
import { SEARXNG_LAUNCHD_LABEL, SEARXNG_UNIT_NAME, searxngAlive, searxngEndpoint, startLocalSearxng } from '../src/searxng-health.ts'

const LIVE = process.env.LIVE_AUTOSTART === '1'
const DARWIN = process.platform === 'darwin'
const ENDPOINT = searxngEndpoint(loadPiConfig(getAgentDir()))

function stopService(): void {
  if (DARWIN) {
    execFileSync('launchctl', ['bootout', `gui/${process.getuid?.()}/${SEARXNG_LAUNCHD_LABEL}`])
  } else {
    execFileSync('systemctl', ['--user', 'stop', SEARXNG_UNIT_NAME])
  }
}

function serviceState(): string {
  if (DARWIN) {
    try {
      const out = execFileSync('launchctl', ['print', `gui/${process.getuid?.()}/${SEARXNG_LAUNCHD_LABEL}`], { encoding: 'utf8' })
      return /state = running/.test(out) ? 'active' : 'inactive'
    } catch {
      return 'inactive' // not loaded
    }
  }
  return execFileSync('systemctl', ['--user', 'is-active', SEARXNG_UNIT_NAME], { encoding: 'utf8' }).trim()
}

describe.skipIf(!LIVE)('live service autostart (real machine)', () => {
  it('stopped service is brought back up', async () => {
    stopService()
    expect(await searxngAlive(ENDPOINT)).toBe(false)
    expect(await startLocalSearxng(ENDPOINT, 45_000)).toBe('up')
    expect(serviceState()).toBe('active')
  }, 60_000)
})
