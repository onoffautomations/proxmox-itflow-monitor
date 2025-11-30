# GitHub Setup Guide

Follow these steps to publish your Proxmox-ITFlow Monitor to GitHub.

## Step 1: Create GitHub Repository

1. Go to https://github.com/new
2. Repository name: `proxmox-itflow-monitor`
3. Description: `Monitor Proxmox VE hosts and VMs with automatic alerts to ITFlow`
4. Choose Public or Private
5. **Do NOT** initialize with README (we already have one)
6. Click "Create repository"

## Step 2: Upload Files

### Option A: Using Git Command Line

```bash
cd /path/to/proxmox-itflow-monitor

# Initialize git repository
git init

# Add all files
git add .

# Make initial commit
git commit -m "Initial commit: Proxmox-ITFlow Monitor v1.0.0"

# Add remote (replace YOUR_USERNAME)
git remote add origin https://github.com/YOUR_USERNAME/proxmox-itflow-monitor.git

# Push to GitHub
git branch -M main
git push -u origin main
```

### Option B: Using GitHub Desktop

1. Open GitHub Desktop
2. File → Add Local Repository
3. Choose the `proxmox-itflow-monitor` folder
4. Click "Publish repository"
5. Choose public/private and click "Publish"

### Option C: Upload via Web Interface

1. Go to your new repository on GitHub
2. Click "uploading an existing file"
3. Drag and drop all files from the `proxmox-itflow-monitor` folder
4. Commit the files

## Step 3: Update README with Correct URLs

After uploading, edit the following files to replace `YOUR_USERNAME` with your actual GitHub username:

- `README.md` - Update all installation commands
- `INSTALLATION.md` - Update wget URLs
- `QUICKSTART.md` - Update wget URLs

You can do this directly on GitHub:
1. Click on the file
2. Click the pencil icon (Edit)
3. Replace `YOUR_USERNAME` with your GitHub username
4. Commit changes

## Step 4: Create a Release (Optional but Recommended)

1. Go to your repository
2. Click "Releases" on the right sidebar
3. Click "Create a new release"
4. Tag version: `v1.0.0`
5. Release title: `Proxmox-ITFlow Monitor v1.0.0`
6. Description:
```
Initial release of Proxmox-ITFlow Monitor

Features:
- Monitor Proxmox host CPU, memory, and disk usage
- Monitor all VMs (QEMU and LXC)
- Automatic alerts to ITFlow
- Interactive installer
- Systemd service integration
- Daily health reports
- Customizable thresholds

Installation:
wget -O - https://raw.githubusercontent.com/YOUR_USERNAME/proxmox-itflow-monitor/main/install.sh | sudo bash
```
7. Click "Publish release"

## Step 5: Test the Installation

Test that your wget installation command works:

```bash
# Try downloading the installer
wget https://raw.githubusercontent.com/YOUR_USERNAME/proxmox-itflow-monitor/main/install.sh

# Check if it downloaded
cat install.sh
```

## Step 6: Add Topics/Tags (Optional)

On your repository homepage:
1. Click the gear icon next to "About"
2. Add topics: `proxmox`, `monitoring`, `itflow`, `alerting`, `systemd`, `python`
3. Save changes

## Step 7: Enable Issues (Recommended)

1. Go to Settings → Features
2. Ensure "Issues" is checked
3. This allows users to report problems

## Directory Structure on GitHub

Your repository should look like this:

```
proxmox-itflow-monitor/
├── .gitignore
├── LICENSE
├── README.md
├── INSTALLATION.md
├── QUICKSTART.md
├── GITHUB_SETUP.md (this file)
├── config.py
├── config.example.json
├── install.sh
├── uninstall.sh
├── itflow_client.py
├── monitor.py
├── proxmox_client.py
└── requirements.txt
```

## Final Installation Command

Once everything is uploaded, your users can install with:

```bash
wget -O - https://raw.githubusercontent.com/YOUR_USERNAME/proxmox-itflow-monitor/main/install.sh | sudo bash
```

## Updating the Repository

When you make changes:

```bash
git add .
git commit -m "Description of changes"
git push
```

## Creating Branches for Development

```bash
# Create development branch
git checkout -b develop

# Make changes, then push
git add .
git commit -m "New feature"
git push -u origin develop

# Merge to main when ready
git checkout main
git merge develop
git push
```

## Troubleshooting

### Files not showing up
- Check `.gitignore` isn't excluding them
- Ensure files are in the correct directory
- Try `git status` to see what's being tracked

### Permission denied when pushing
- Check you're logged into the correct GitHub account
- Verify repository ownership
- Try using HTTPS or SSH depending on your setup

### Old commit messages
Use `git commit --amend` to change the last commit message before pushing

---

That's it! Your monitoring tool is now available on GitHub for easy installation.
