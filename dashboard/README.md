# Tetouan Electricity Dashboard

## Run locally

From the repository root:

```bash
pip install -r requirements.txt
streamlit run dashboard/app.py
```

The app reads CSV outputs from `data/processed/` and fitted Random Forest models from `models/`. Keep the repository folder structure unchanged.

## Deploy publicly with Streamlit Community Cloud

1. Push the complete repository to a public GitHub repository.
2. Open Streamlit Community Cloud and sign in with GitHub.
3. Create a new app and select this repository.
4. Set the main file path to `dashboard/app.py`.
5. Deploy and test the generated public URL in a private/incognito browser window to confirm that it opens without requiring the viewer to sign in.

The app is a historical-data academic prototype. Its forecast simulator selects a timestamp from the 2017 dataset; it is not a live electricity monitoring service.
