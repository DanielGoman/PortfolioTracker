# Lessons: PortfolioTracker

## Commands & Performance
- **Problem**: Large bootstrapping tasks (scaffolding + dependency installation) in sub-agents can take unexpectedly long or hang.
- **Pattern**: `npm install`, `npm create vite`, and similar setup commands generate high-volume output and have high latency.
- **Solution**: 
    1. Break setup phases into granular, sequential tasks.
    2. Use silent/quiet flags (`--silent`, `--no-progress`) to reduce context/processing overhead.
    3. Run heavy bootstrapping commands directly in the main loop with `run_shell_command` for better visibility and reliability.
    4. **Mandatory**: Always use non-interactive flags (e.g., `-y`, `--yes`, `--no-interactive`) or pipe responses (e.g., `echo y | ...`) for commands that typically request manual input.
