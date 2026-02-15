import argparse
import subprocess
import sys
import shutil

class GitWorkflow:
    def __init__(self):
        self.summary = []

    def run_command(self, command, cwd=None):
        try:
            result = subprocess.run(
                command,
                cwd=cwd,
                shell=True,
                check=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            return True, result.stdout.strip()
        except subprocess.CalledProcessError as e:
            return False, e.stderr.strip()

    def log_step(self, step, status, details=""):
        icon = "✅" if status == "Success" else "❌" if status == "Failed" else "⚠️"
        self.summary.append({"Step": step, "Status": f"{icon} {status}", "Details": details})
        print(f"[{step}] {status}: {details}")

    def print_summary(self):
        print("\n## 📋 Operation Summary")
        print("| Step | Status | Details |")
        print("|------|--------|---------|")
        for item in self.summary:
            # Escape pipes in details to prevent breaking markdown table
            details = item['Details'].replace("|", "\|").replace("\n", "<br>")
            print(f"| {item['Step']} | {item['Status']} | {details} |")

    def get_git_config(self, key):
        success, output = self.run_command(f"git config {key}")
        return output if success else None

    def execute(self, args):
        # 1. Configure User
        user_name = args.user_name or self.get_git_config("user.name")
        user_email = args.user_email or self.get_git_config("user.email")

        if args.user_name:
            success, out = self.run_command(f"git config user.name '{args.user_name}'")
            self.log_step("Config User Name", "Success" if success else "Failed", f"Set to {args.user_name}" if success else out)
        elif not user_name:
            self.log_step("Config User Name", "Failed", "User name not set and not provided.")
            self.print_summary()
            return

        if args.user_email:
            success, out = self.run_command(f"git config user.email '{args.user_email}'")
            self.log_step("Config User Email", "Success" if success else "Failed", f"Set to {args.user_email}" if success else out)
        elif not user_email:
            self.log_step("Config User Email", "Failed", "User email not set and not provided.")
            self.print_summary()
            return
            
        if not args.user_name and user_name:
             self.log_step("Check User Name", "Success", f"Using current: {user_name}")
        if not args.user_email and user_email:
             self.log_step("Check User Email", "Success", f"Using current: {user_email}")

        # 2. Handle Branch
        current_branch = self.get_git_config("--short HEAD2") # Mistake in command, fixing below
        success, current_branch = self.run_command("git rev-parse --abbrev-ref HEAD")
        
        target_branch = args.branch or current_branch
        
        if target_branch != current_branch:
            # Check if branch exists
            success, _ = self.run_command(f"git rev-parse --verify {target_branch}")
            if success:
                # Switch to existing
                s, o = self.run_command(f"git checkout {target_branch}")
                self.log_step(f"Switch Branch", "Success" if s else "Failed", f"Switched to {target_branch}" if s else o)
            else:
                # Create new
                s, o = self.run_command(f"git checkout -b {target_branch}")
                self.log_step(f"Create Branch", "Success" if s else "Failed", f"Created and switched to {target_branch}" if s else o)
        else:
            self.log_step("Check Branch", "Success", f"Already on {target_branch}")

        # 3. Add Changes
        s, o = self.run_command("git add .")
        self.log_step("Git Add", "Success" if s else "Failed", "Added all changes" if s else o)
        if not s: 
            self.print_summary()
            return

        # 4. Commit
        # Check if there are changes to commit
        s, status_out = self.run_command("git status --porcelain")
        if not status_out:
            self.log_step("Git Commit", "Skipped", "No changes to commit")
        else:
            s, o = self.run_command(f"git commit -m \"{args.message}\"")
            self.log_step("Git Commit", "Success" if s else "Failed", args.message if s else o)
            if not s:
                self.print_summary()
                return

        # 5. Push
        # Check remote
        s, o = self.run_command(f"git push -u origin {target_branch}")
        self.log_step("Git Push", "Success" if s else "Failed", f"Pushed to origin/{target_branch}" if s else o)

        self.print_summary()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Automated Git Workflow")
    parser.add_argument("-m", "--message", required=True, help="Commit message")
    parser.add_argument("-b", "--branch", help="Target branch name")
    parser.add_argument("--user-name", help="Git user name")
    parser.add_argument("--user-email", help="Git user email")

    args = parser.parse_args()
    
    workflow = GitWorkflow()
    workflow.execute(args)
