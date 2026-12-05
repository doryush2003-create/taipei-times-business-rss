# Taipei Times Business RSS

This repository generates an RSS 2.0 feed from the Taipei Times Business section:

https://www.taipeitimes.com/News/biz

## Setup

1. Create a new **public** repository on GitHub, for example `taipei-times-business-rss`.
2. Upload all files from this project, including the hidden `.github` folder.
3. Open **Settings → Pages**.
4. Under **Build and deployment**, choose **Deploy from a branch**.
5. Choose branch **main** and folder **/(root)**, then Save.
6. Open **Actions**, select **Update Taipei Times Business RSS**, and click **Run workflow**.
7. After the workflow succeeds and GitHub Pages finishes publishing, your feed URL will be:

   `https://YOUR-GITHUB-USERNAME.github.io/taipei-times-business-rss/feed.xml`

Replace `YOUR-GITHUB-USERNAME` with your GitHub username. If you chose a different repository name, use that name in the URL.

## Automatic updates

GitHub Actions checks the Business section twice an hour (at minutes 7 and 37, UTC). GitHub may delay scheduled runs, so this is not an exact-time guarantee. You can also run the workflow manually from the Actions tab.

## Notes

- The feed contains article titles, links, short excerpts, and publication dates when available on the section page.
- It is a generated feed, not an official Taipei Times feed.
- If Taipei Times changes its page structure or blocks automated requests, the workflow may fail. Check the Actions log for details.
- The script only reads the publicly accessible section page and does not attempt to bypass access controls.
