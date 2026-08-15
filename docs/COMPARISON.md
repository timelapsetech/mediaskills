# Comparison: mediaskills vs alternatives

| Approach | Best for | Trade-offs |
| --- | --- | --- |
| **mediaskills** | Agents and humans needing repeatable media workflows with JSON outputs | Requires local ffmpeg/uv; not a hosted API |
| **Raw ffmpeg CLI** | One-off expert commands | No stable JSON contract; agents invent flags |
| **Custom MCP server** | Tight product integration | Maintenance burden; not portable across agents |
| **Cloud transcoding APIs** | Scale, managed codecs | Cost, upload latency, less offline control |

## When to use mediaskills

- Cursor / Claude Code / Codex skills workflows
- Offline or privacy-sensitive media on disk
- Chained steps (probe → trim → transcode → captions)
- Teaching agents broadcast-adjacent concepts (timecode, SCC)

## When not to use

- Frame-accurate finishing in Avid/Resolve (use NLE tools)
- Legal caption certification (heuristics only here)
- Real-time streaming transcoding
- Heavy ML beyond faster-whisper (no built-in vision model)

## Demo walkthrough (~2 minutes)

```bash
# 1. Install skill into your agent environment
npx skills add timelapsetech/mediaskills@v0.1.5 --skill install-media-tools
npx skills add timelapsetech/mediaskills@v0.1.5 --skill inspect

# 2. Verify tools
bash <install-media-tools_skill_directory>/scripts/doctor.sh

# 3. Probe a file (use tests/fixtures/sample.mp4 in this repo)
uv run <inspect_skill_directory>/scripts/describe.py --input tests/fixtures/sample.mp4

# 4. Trim (video-transformation skill)
uv run <video-transformation_skill_directory>/scripts/trim.py --input tests/fixtures/sample.mp4 --start 0 --end 0.5

# 5. Timecode check
uv run <timecode_skill_directory>/scripts/to_seconds.py --timecode 00:00:01;00 --fps 29.97
```

Each step prints JSON with `ok`, `op`, and `data` — agents parse the last stdout line.
