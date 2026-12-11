# Remote Job Board

A free board of remote jobs from around the world, for everyone.

- **New jobs every hour.** Tech, design, marketing, support, admin, sales, writing and more, pulled from the public feeds of We Work Remotely, Remote OK and Jobicy. Each job links back to its original post, as those sites ask.
- **Filter by where you live.** Every job is tagged with the regions it hires from, so people only see jobs they can actually apply for.
- **Search 40 more job sites in one click.** Global boards, remote boards, freelance platforms, regional boards (Philippines, India, UK, Europe, Latin America, Middle East, Africa, Canada, Australia) and assistant agencies.
- **AI application helper.** Builds a ready-made prompt for a fit and scam check, resume, cover letter, pitch, application answers or interview prep. Visitors paste it into ChatGPT, Claude or Gemini (free accounts work).

It costs nothing to run: GitHub hosts the site and updates the jobs for free.

## Put it online (about 15 minutes, one time)

1. **Make a GitHub account** at https://github.com/signup (free).
2. **Create a repository.** Click **+** (top right) → **New repository**.
   - Name: `va-job-board` (or any name you like)
   - Choose **Public**
   - Click **Create repository**.
3. **Upload the files.** On the new repository page, click **uploading an existing file**. Unzip this package on your computer, open the `va-job-board` folder, select **everything inside it** (including the `.github` folder) and drag it into the page. Click **Commit changes**.
   - Check that you see `.github`, `data`, `scripts`, `index.html` and `README.md` in the repository. If `.github` is missing, upload that folder on its own the same way.
4. **Allow the robot to save jobs.** Go to **Settings** → **Actions** → **General** → under **Workflow permissions** choose **Read and write permissions** → **Save**.
5. **Turn on the website.** Go to **Settings** → **Pages** → under **Build and deployment**, set **Source** to **GitHub Actions**.
6. **Run it the first time.** Go to the **Actions** tab → click **Update jobs and publish site** → **Run workflow** → **Run workflow**. Wait 1-2 minutes until it shows a green check.
7. **Open your site** at `https://YOUR-USERNAME.github.io/va-job-board/` (the link also appears in **Settings** → **Pages**).

From now on it updates by itself every hour, even when your computer is off.

## Optional: your own domain (like vajobboard.com)

Buy a domain from any registrar (about US$10-15 a year), then in **Settings** → **Pages** → **Custom domain** type it in and follow GitHub's instructions for the DNS records.

## Changing things

- **Text and design:** edit `index.html` (click it on GitHub → pencil icon → **Commit changes**). The site updates in a minute or two.
- **Which jobs are kept:** edit the lists near the top of `scripts/fetch_jobs.py`:
  - `CATEGORIES` sorts jobs into categories.
  - `REGIONS` reads each job's location and tags the parts of the world it hires from.
  - `keep()` decides which jobs are kept (right now: every job with a title and a link).
- **How often it updates:** edit the `cron` line in `.github/workflows/update-jobs.yml`. `17 * * * *` means every hour; `17 */3 * * *` means every 3 hours.

## Good to know

- GitHub may run the hourly update a few minutes late when it's busy. That's normal.
- GitHub can pause scheduled updates on repositories with no activity for 60 days. The hourly job saves its job list to the repository, which normally keeps it active; if it ever stops, open the **Actions** tab and click **Enable workflow**.
- If one job feed is down, the others still update. Jobs are removed after 14 days.
- LinkedIn, Indeed, Upwork, OnlineJobs.ph, JobStreet and other big boards don't offer public feeds and don't allow copying their listings, so they appear as search links instead of in the job list.
- Job sources and their terms: [We Work Remotely RSS](https://weworkremotely.com/remote-job-rss-feed), [Remote OK API](https://remoteok.com/api), [Jobicy API](https://jobicy.com/jobs-rss-feed). Keep the links back to them.
