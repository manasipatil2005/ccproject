Deploying to Cloud Run
----------------------

1. Build and push the container (using Cloud Build):

```bash
gcloud builds submit --tag gcr.io/$PROJECT_ID/ccproject:latest
```

2. Deploy to Cloud Run:

```bash
gcloud run deploy ccproject \
  --image gcr.io/$PROJECT_ID/ccproject:latest \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated
```

Notes:
- Grant the Cloud Run service account Firestore permissions (e.g. `roles/datastore.user` / `roles/firestore.user`).
- Prefer Workload Identity / IAM service account instead of embedding JSON keys. If you must use a JSON key, store it in Secret Manager and mount it into the container.
- Set environment variables (FIREBASE_WEB_API_KEY, etc.) via `--set-env-vars` or in the Cloud Run service settings.

Workload Identity (recommended)
--------------------------------
- Create or choose a Google Cloud service account with Firestore access.
- When deploying to Cloud Run, use `--service-account` to run the service as that service account.
  Example:

```bash
gcloud run deploy ccproject --image gcr.io/$PROJECT_ID/ccproject:latest \
  --platform managed --region us-central1 --allow-unauthenticated \
  --service-account my-firestore-sa@$PROJECT_ID.iam.gserviceaccount.com \
  --set-env-vars FIREBASE_WEB_API_KEY=$FIREBASE_WEB_API_KEY
```

Using Secret Manager for JSON keys (if not using Workload Identity)
------------------------------------------------------------------
1. Upload JSON key to Secret Manager:

```bash
gcloud secrets create firebase-sa-key --data-file=/path/to/service-account.json
```

2. Grant the Cloud Run runtime service account access to the secret:

```bash
gcloud secrets add-iam-policy-binding firebase-sa-key \
  --member="serviceAccount:$(gcloud run services describe ccproject --platform managed --region us-central1 --format='value(spec.template.spec.serviceAccountName)')@${PROJECT_ID}.iam.gserviceaccount.com" \
  --role="roles/secretmanager.secretAccessor"
```

3. When deploying, mount the secret as an environment variable:

```bash
gcloud run deploy ccproject --image gcr.io/$PROJECT_ID/ccproject:latest \
  --platform managed --region us-central1 --allow-unauthenticated \
  --set-secrets GOOGLE_APPLICATION_CREDENTIALS=projects/$PROJECT_ID/secrets/firebase-sa-key:latest \
  --set-env-vars FIREBASE_WEB_API_KEY=$FIREBASE_WEB_API_KEY
```


Example with env vars:

```bash
gcloud run deploy ccproject --image gcr.io/$PROJECT_ID/ccproject:latest \
  --platform managed --region us-central1 --allow-unauthenticated \
  --set-env-vars FIREBASE_WEB_API_KEY=$FIREBASE_WEB_API_KEY
```
