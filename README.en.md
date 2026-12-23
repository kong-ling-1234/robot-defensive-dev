# Robot Defensive Dev

[简体中文](README.md) · [Contributing](CONTRIBUTING.md) · [Report a test](https://github.com/kong-ling-1234/robot-defensive-dev/issues/new/choose) · [Apache-2.0](LICENSE)

A Codex skill for debugging robot motion, with two standalone Python tools. Compare a commanded move with observed feedback, or find the first stale command sent after a timeout. The included synthetic examples run without ROS, an SDK, Codex or hardware.

## Try it offline

Use Git and Python 3. The tools use only the standard library. On Windows, replace `python3` with `py -3`.

```sh
git clone https://github.com/kong-ling-1234/robot-defensive-dev.git
cd robot-defensive-dev
python3 -m unittest discover -s tests -v
python3 scripts/motion_metrics.py --metric endpoint examples/before.csv examples/after.csv
```

Look for `OK` after the tests. For the two synthetic runs, compare the JSON fields `before.performance` and `after.performance`.

| Run | Target | Measured | Endpoint error | Expected status |
| --- | ---: | ---: | ---: | --- |
| Before | 2.00 m | 1.20 m | 40% | `outside_tolerance` |
| After | 2.00 m | 1.40 m | 30% | `normal` |

Changing the last measurement in the second file to 1.39 produces 30.5% error. Restore it before running the suite again. The metrics tool returns 0 for a completed calculation, including a result outside tolerance.

## Catch a stale command

Run these commands in Bash. In PowerShell, use `Get-Content examples/recovery.trace | py -3 scripts/check_trace.py --ttl-ms 100` and change the filename for the second case.

```sh
python3 scripts/check_trace.py --ttl-ms 100 < examples/recovery.trace
python3 scripts/check_trace.py --ttl-ms 100 < examples/stale.trace
```

The first trace passes after recovery, reauthorization and a new command. **The second is expected to fail** at line 5. A command received at 5 ms with a synthetic lifetime of 100 ms can be sent at 104 ms but has expired at 105 ms.

Each line contains a monotonic integer time in milliseconds, an event and, for `cmd` or `send`, an intent ID. Use `arm` to record authorization, `cmd` for a fresh intent, `send` for a task output, `tick` for elapsed time, `fault` for lost eligibility, `clear` for reset, and `end` to finish. IDs must be unique per original intent. Exit codes are 0 for no observed violation, 1 for a violation, and 2 for invalid or incomplete input. The model assumes a single source, latest command wins and latched faults.

## Install for local Codex

Review [SKILL.md](SKILL.md) first. The instructions and reference notes are in Chinese. You can request the report in your own language. To install across projects, clone into the [user skills directory](https://developers.openai.com/codex/skills/). Avoid duplicate installations with the same name.

```sh
git clone https://github.com/kong-ling-1234/robot-defensive-dev.git "$HOME/.agents/skills/robot-defensive-dev"
```

Try this prompt in your robotics project.

> Use $robot-defensive-dev to reproduce stale velocity forwarding after navigation exits. Use a fake actuator and clock. Report the first expired send, apply a minimal fix, and rerun the same inputs. Work offline only. Do not connect to hardware.

For your own data, export UTF-8 CSV with columns `t_ms,target,actual`. Use consistent units, reference frames, timestamps and test phases. For endpoint tests use displacement from the start. Tracking error divides total absolute error by total absolute target over the selected nonzero samples. Evaluate zero targets separately with absolute criteria.

## Scope and safety

The default ±30% tolerance includes both endpoints and applies only to motion performance. It never relaxes stopping, obstacle clearance, operating limits or independent protection. Both tools run offline. The skill can guide Codex to run project code, so specify the authorized environment. Hardware trials need appropriate permission, supervision, feedback and an independent stop path. These tests do not certify a robot or confirm physical stopping.

See the [contribution guide](CONTRIBUTING.md) for sharing redacted results. Licensed under [Apache-2.0](LICENSE).
