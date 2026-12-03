# Setup (about 10 minutes, on a computer)

1. On GitHub, create a new **public** repository named `guillotine-watch`.
2. Unzip, then use **Add file > Upload files** for everything except the `.github` folder. Commit to `main`.
3. **Add file > Create new file**. Type `.github/workflows/check.yml` as the name, paste in the contents of `check.yml`, commit.
4. **Settings > Pages**: Deploy from a branch, `main`, `/ (root)`.
5. **Actions** tab > Check stock > Run workflow. (If saving results fails: Settings > Actions > General > Workflow permissions > Read and write.)

App link: https://amyfisher07.github.io/guillotine-watch/

# Send to your friend

> Open https://amyfisher07.github.io/guillotine-watch/ on your phone.
> iPhone: in Safari, Share > Add to Home Screen. Android: in Chrome, menu > Add to Home screen.
> Then install the free "ntfy" app and subscribe to the topic shown in the app. Allow notifications.

Once they're subscribed, run the workflow again with **Send a test notification** ticked.

# Good to know
- Checks are scheduled twice an hour. GitHub can run them late.
- You get one alert each time a shop flips to in stock, at $30 or less before shipping.
- The topic name is visible in the public repo, so anyone who finds it could send to it.
- A shop showing "Couldn't read" is blocking the checker or has changed its page. It sends no alerts.
- Add shops in `config.json`.
- When your friend has the game, disable the workflow in the Actions tab.
