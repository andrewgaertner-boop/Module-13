# Module 13 Reflection

I already had register/login and JWT working from Module 12, so most of this week was wiring a real front end on top of that and proving it with Playwright.

The awkward bit was using the same URL for the page and the API. `GET /register` serves the HTML form, and the form’s `fetch` hits `POST /register` with JSON. Same idea for login. Once that clicked, the rest was mostly JS validation and making sure error text matched what the tests look for.

I kept the DB username field even though the forms only ask for email. The schema fills username from the part before `@` if you don’t send one. That saved me from adding an extra field just to satisfy the model.

Playwright in GitHub Actions was finicky the first time — the API has to be up before the browser tests run, and Chromium needs the OS packages. Splitting unit/integration from E2E helped; coverage on the browser tests was just noise.

Short passwords never leave the browser. Wrong passwords do hit the server, get a 401, and the page shows “Invalid credentials.” That split matches the rubric and also matches how you’d actually use the site.

Next module is the calculation BREAD UI using the token we already store.
