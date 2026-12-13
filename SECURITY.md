# Security: Google Maps browser key

## Historical key exposure

An earlier public version of this repository contained a Google Maps browser
API key in the former src/client-config.js file. The current main branch no
longer tracks that file or includes this historical key. **Old Git commits
may still contain it.** Deleting the file in a later commit does not revoke
the key or remove historical Git objects.

Google Maps JavaScript browser keys are visible to website visitors by design.
Vite variables starting with VITE_ are also embedded in browser builds.
The correct protection is **Google Cloud key restrictions and usage monitoring**,
not assuming that a browser key can remain secret.

## Google Cloud project owner checklist

1. Open https://console.cloud.google.com/apis/credentials and find the old
   Google Maps key. Verify its active status, restrictions, usage and billing
   in the correct Google Cloud project. Do not paste key values into issues.
2. **If unused, disable or delete the old key**. If still used, create a
   replacement key first and configure:
   - Application restriction: **Websites (HTTP referrers)**, limited to the
     actual deployed website origin(s). Add localhost only when necessary.
     Do not allow unrelated sites or overly broad wildcards.
   - API restriction: **Restrict key** to the Maps JavaScript API and only
     other Google Maps services actually required by the application.
   - Appropriate usage quotas, monitoring, alerts, and billing review.
3. Configure the replacement through the ignored .env.local file for local
   work or a protected deployment/build environment using
   VITE_GOOGLE_MAPS_API_KEY. The resulting browser build exposes this value
   to visitors, which is why restrictions are essential.
4. Verify the map loads in the authorized site and that requests from
   unrelated websites are rejected. **Disable/delete the old key** after
   consumers have been migrated.
5. If required by your security policy, coordinate a historical Git rewrite
   with collaborators *after* invalidating the old key. Rewriting commit
   history is disruptive and can invalidate PR references and clones; even
   a force push does not erase external clones or all GitHub caches.

Google Cloud security guidance:
https://developers.google.com/maps/api-security-best-practices

GitHub history-removal guidance:
https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository

The GitHub source-code connection cannot access Google Cloud API key
administration or confirm whether the old key is currently active.

## Preventing a repeat

The repository now has an automated secret guard in
.github/workflows/secret-guard.yml, backed by
scripts/check_committed_secrets.py.

The guard rejects recognizable Google API keys, some other common key
patterns, private credential file extensions, .env files (except the
safe .env.example), and reintroduction of src/client-config.js.
It reports filenames and categories only, never matched values.

Run locally before committing:

    python3 scripts/check_committed_secrets.py --self-test
    python3 scripts/check_committed_secrets.py

This checks the **current tracked tree only**, not all historical commits.
It is a supplemental protection, not a replacement for credential rotation,
restricted Google Cloud keys, GitHub push protection, or a full-history scan.
