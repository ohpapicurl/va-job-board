# Pinoy Remote Jobs

Free international remote jobs for Filipinos who want to land clients abroad.

- **Only jobs open to the Philippines.** New jobs every hour from the public feeds of We Work Remotely, Remote OK and Jobicy, kept only when they hire worldwide or in Asia. Jobs that need you to live in another country, or speak another language, are left out. Each job links back to its original post, as those sites ask.
- **Pay in pesos.** Posted pay is converted to an approximate peso amount per month or hour, using daily rates from Exchange Rate API (credited on the site).
- **Philippine time.** A live clock shows Manila time next to New York, Los Angeles, London and Sydney.
- **More places to find clients.** One-click searches on OnlineJobs.ph, VirtualStaff.ph, JobStreet, Indeed PH, Upwork, agencies that hire Filipinos, and more.
- **Getting paid and staying safe.** Practical tips for working with foreign clients and spotting scams common in the Philippines.
- **AI application helper.** Builds a ready-made prompt for a fit and scam check, resume, cover letter, OLJ/Upwork pitch, application answers or interview prep. Paste it into ChatGPT, Claude or Gemini (free accounts work).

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
  - `keep()` decides which jobs are kept: open to the Philippines (worldwide or Asia), no other country in the title, no other language required.
- **How often it updates:** edit the `cron` line in `.github/workflows/update-jobs.yml`. `17 * * * *` means every hour; `17 */3 * * *` means every 3 hours.

## Good to know

- GitHub may run the hourly update a few minutes late when it's busy. That's normal.
- GitHub can pause scheduled updates on repositories with no activity for 60 days. The hourly job saves its job list to the repository, which normally keeps it active; if it ever stops, open the **Actions** tab and click **Enable workflow**.
- If one job feed is down, the others still update. Jobs are removed after 14 days.
- LinkedIn, Indeed, Upwork, OnlineJobs.ph, JobStreet and other big boards don't offer public feeds and don't allow copying their listings, so they appear as search links instead of in the job list.
- Job sources and their terms: [We Work Remotely RSS](https://weworkremotely.com/remote-job-rss-feed), [Remote OK API](https://remoteok.com/api), [Jobicy API](https://jobicy.com/jobs-rss-feed). Keep the links back to them.
