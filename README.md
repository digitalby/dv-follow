# dv-follow

A CLI tool that checks your Diversity Visa (DV) Lottery case status on the official ESC portal and notifies you when it changes.

## What it does

- Opens a browser to the DV Entrant Status Check page
- Fills in your case details automatically
- Pauses for you to solve the CAPTCHA manually
- Reads and stores the result locally
- Notifies you through one or more channels if your status changed

Supports multiple cases and multiple notification methods (console, email, Telegram, macOS desktop).

## Setup

Requires Python 3.10+ and Chrome.

```sh
pip install .
dv-follow config --init
```

Edit the generated config file (location printed by `dv-follow config`) with your case details and preferred notifiers. See `config.example.yaml` for the full schema.

## Usage

```
dv-follow check          # check all configured cases
dv-follow history        # show past results
dv-follow history --case LABEL
dv-follow config         # show current config path and contents
```

The `check` command launches a browser window. You will need to solve the CAPTCHA by hand — the tool waits for you to press Enter before it continues.

## How notifications work

Console output runs every time. Email, Telegram, and desktop notifications only fire when the status text differs from the last recorded check, so you won't get spammed on repeat runs.

## Regarding automated access to state.gov

`dvprogram.state.gov` is protected by Cloudflare and actively blocks programmatic HTTP requests at the network layer. The site does not serve a `robots.txt` — all automated requests receive a 403. This tool uses `undetected-chromedriver` to open a real browser session, and it requires manual human interaction (CAPTCHA solving) to proceed. It does **not** make headless background requests or attempt to bypass CAPTCHA challenges programmatically.

Users should be aware that:

- The U.S. Department of State has not published an explicit acceptable-use policy for automated access to `dvprogram.state.gov`.
- The Cloudflare protection is a clear technical signal that unsupervised automated access is unwelcome.
- Federal computer systems are subject to 18 U.S.C. § 1030 (the Computer Fraud and Abuse Act).
- The State Department's technical controls and policies may change at any time without notice.

**You are solely responsible for how you use this tool and for ensuring your use complies with all applicable laws, regulations, and terms of service.**

## Disclaimer

THIS SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE, AND NONINFRINGEMENT.

IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES, OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT, OR OTHERWISE, ARISING FROM, OUT OF, OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.

The authors make **no guarantees** regarding:

- The accuracy, completeness, or timeliness of any status information retrieved
- Continued functionality, as the target website's structure or protections may change
- Legal compliance in any jurisdiction — **you assume all risk**
- The effect of using this tool on your DV Lottery application or immigration case

This project is not affiliated with, endorsed by, or in any way associated with the U.S. Department of State, the U.S. government, or any government agency. "Diversity Visa" and "DV Lottery" are terms used by the U.S. Department of State; their use here is purely descriptive.

## License

MIT
