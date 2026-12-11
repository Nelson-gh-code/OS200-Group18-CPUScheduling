# Group Project Submission & Logistics Guide

Use this checklist to complete the GitHub, Video, Report, and Zip submission requirements from the assignment brief.

## 1. GitHub Setup (Crucial for 10 Individual Marks + Verification)
- Rename your repository to `OS200-GroupNN-CPUScheduling` (replace `NN` with your assigned group number, e.g., `OS200-Group04-CPUScheduling`).
- Make the repository **public** or add the lecturer's GitHub username as a collaborator on day one.
- Each member **must** configure Git on their own machine with their real name and student email:
  ```bash
  git config user.name "Full Name"
  git config user.email "student_email@..."
  ```
- Use feature branches and Pull Requests per module (another member reviews & merges):
  - `feature/module1-fcfs-sjf-srtf` (Nelson Joseph)
  - `feature/module2-rr-priority-aging` (Livingstone Emmanuel)
  - `feature/module3-mlfq-cs` (Kusi Paul)
- Make **at least 10 meaningful commits per member spread over at least 3 different weeks** (do NOT upload everything in one commit and do NOT `git push --force` on `main`).

## 2. Files Required in Final Zip (`OS200_GroupNN_CPUScheduling.zip`)
- `GroupNN_members.txt` — Full names, index numbers, GitHub usernames, and module owned (see `GroupNN_members.txt` template in this folder).
- `GroupNN_repo.txt` — Repository URL, final commit hash (`git rev-parse HEAD`), and unlisted YouTube/Drive video link (if not embedding the `.mp4` directly).
- `GroupNN_gitlog.txt` — Generated via:
  ```bash
  git log --all --pretty=format:"%h | %an | %ae | %ad | %s" --date=iso > GroupNN_gitlog.txt
  ```
- `GroupNN_contributors.png` — Screenshot of GitHub **Insights -> Contributors**.
- `GroupNN_shortlog.png` — Screenshot of `git shortlog -sne`.
- `GroupNN_report.pdf` — 6–10 pages covering: architecture/design, results tables & charts on the 4 test inputs, algorithm comparison, member contributions, and AI-tool usage disclosure (if used for learning).
- `GroupNN_video.mp4` (or link in `GroupNN_repo.txt`) — 12–18 minute **unedited continuous** recording with all 3 members physically in frame, student IDs shown in the first 60s, live clock with seconds visible (the GUI includes a live `HH:MM:SS` clock in the top-right!), live parameter change on camera, comparison conclusion, and cross-member Q&A without notes.
