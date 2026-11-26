Use this file to provide workspace-specific custom instructions to Copilot. For more details, visit https://code.visualstudio.com/docs/copilot/copilot-customization#_use-a-githubcopilotinstructionsmd-file.

## Project Checklist

- [x] Verify that this file exists in the `.github` directory.
- [x] Clarify Project Requirements: Python, Django, Django Templates, Bootstrap 5, and SQLite were specified.
- [x] Scaffold the Project: Created the Django project and the `accounts`, `doctors`, `appointments`, and `core` apps in the workspace root.
- [x] Customize the Project: Implemented the homepage, role-based accounts, doctor discovery and profiles, availability, appointment booking, and admin management.
- [x] Install Required Extensions: No extensions were specified or required for this project.
- [x] Compile the Project: Django checks and all 24 tests pass; migrations are current.
- [x] Create and Run Task: No VS Code task is needed; use the documented Django `runserver` command.
- [x] Launch the Project: Debug server was started after the user confirmed.
- [x] Ensure Documentation is Complete: `README.md` and this file are current, and this file contains no HTML comments.

## Execution Guidelines

### Progress Tracking
- Use the available todo list to track progress through this checklist.
- After completing each step, mark it complete and add a summary.
- Read the current todo list status before starting each new step.

### Communication Rules
- Avoid verbose explanations or printing full command outputs.
- Do not explain project structure unless asked.
- If a step is skipped, state that briefly (for example, "No extensions needed").
- Keep explanations concise and focused.

### Development Rules
- Use `.` as the working directory unless the user specifies otherwise.
- Avoid adding media or external links unless explicitly requested.
- Use placeholders only with a note that they should be replaced.
- Use VS Code API tools only for VS Code extension projects.
- Once the project is created, it is already open in VS Code; do not suggest commands to open it again.
- Follow any additional rules in project setup information.

### Folder Creation Rules
- Always use the current directory as the project root.
- If running terminal commands, ensure they use the current directory as the working directory.
- Do not create a new project folder unless explicitly requested, other than `.vscode` for a `tasks.json` file.
- If a scaffolding command rejects the folder name, ask the user to create a correctly named folder and reopen it.

### Extension Installation Rules
- Install only extensions explicitly specified by project setup information.

### Project Content Rules
- If the user has not specified project details, assume they want a "Hello World" project as a starting point.
- Avoid adding links, URLs, files, folders, or integrations that are not explicitly required.
- Do not generate images, videos, or other media unless explicitly requested.
- If media assets are used as placeholders, tell the user to replace them with actual assets.
- Ensure generated components serve a clear purpose in the requested workflow.
- If a feature is assumed but not confirmed, ask the user before including it.
- For VS Code extensions, use VS Code API tools to find relevant API references and samples.

### Task Completion Rules
- The project is successfully scaffolded and compiles without errors.
- This `copilot-instructions.md` file exists in `.github`.
- `README.md` exists and is up to date.
- The user has clear instructions to debug and launch the project.

Before starting a new task in this plan, update progress in the plan. Work through checklist items systematically, communicate concisely, and follow development best practices.
