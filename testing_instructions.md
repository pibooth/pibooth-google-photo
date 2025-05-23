To ensure a fresh OAuth consent flow when testing the `pibooth-google-photo` plugin after the scope changes, follow these steps:

The `pibooth-google-photo` plugin caches the OAuth token in a file named `.google_token.json`. This file is typically located in the pibooth configuration directory. By default, this is `~/.config/pibooth/` or in the current working directory if pibooth is run with the `--config` flag pointing elsewhere.

To ensure a fresh OAuth consent flow, you need to remove this cached token file. You can do this in two ways:

1.  **Manually delete the file:**
    *   Navigate to the pibooth configuration directory.
    *   Delete the `.google_token.json` file.

2.  **Use the `pibooth --reset` command:**
    *   Run the command `pibooth --reset` in your terminal.
    *   This command triggers the `pibooth_reset` hook in the plugin. The `pibooth-google-photo` plugin's `pibooth_reset` hook is implemented to remove the `.google_token.json` file when the `hard` parameter is `True`. The `pibooth --reset` command effectively calls this hook with `hard=True`, thus deleting the cached token file.

After performing either of these actions, the next time you run pibooth and the Google Photos plugin attempts to authenticate, you will be guided through the full OAuth consent flow. This will allow you to verify that the newly configured permission scopes are being requested correctly.
