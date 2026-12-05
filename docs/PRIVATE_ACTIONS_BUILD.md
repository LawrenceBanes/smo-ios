# Private game build through GitHub Actions

The public source fork includes `.github/workflows/private-unsigned-ipa.yml`.
It uses GitHub's `xcode-27` Apple Silicon runner and is started manually from
the fork's default branch. The workflow downloads inputs to the disposable
runner's temporary directory, runs the normal upstream input/version/integrity
checks, and removes those files after the job. It does not use GitHub Actions
artifacts, caches, Releases, or commits for game files or the IPA. Build logs,
the receipt, and the IPA go only to the configured private S3 bucket.

## One-time private storage setup

Use an S3 bucket you control. Enable S3 Block Public Access at the account and
bucket levels, Object Ownership `Bucket owner enforced`, and default SSE-KMS
encryption. Do not add a public bucket policy. Create an IAM role for GitHub
Actions OIDC with this trust condition:

```json
{
  "Version": "2012-10-17",
  "Statement": [{
    "Effect": "Allow",
    "Principal": {"Federated": "arn:aws:iam::<ACCOUNT_ID>:oidc-provider/token.actions.githubusercontent.com"},
    "Action": "sts:AssumeRoleWithWebIdentity",
    "Condition": {
      "StringEquals": {
        "token.actions.githubusercontent.com:aud": "sts.amazonaws.com",
        "token.actions.githubusercontent.com:sub": "repo:LawrenceBanes/smo-ios:ref:refs/heads/main"
      }
    }
  }]
}
```

Limit the role's S3 permissions to `s3:GetObject` for
`arn:aws:s3:::<BUCKET>/smo-ios/inputs/*` and `s3:PutObject` for
`arn:aws:s3:::<BUCKET>/smo-ios/runs/*`. The bucket policy should enforce TLS
and its default encryption. Set a lifecycle rule for the `smo-ios/runs/`
prefix to expire build logs and IPA objects after a short retention period you
choose. Use KMS permissions only for the bucket's selected key.

In **LawrenceBanes/smo-ios → Settings → Secrets and variables → Actions**,
add:

- Repository variable `ODYSSEY_AWS_REGION` — the bucket's AWS region.
- Repository variable `ODYSSEY_S3_BUCKET` — the bucket name, without `s3://`.
- Repository secret `ODYSSEY_AWS_ROLE_ARN` — the OIDC role ARN.

No long-lived AWS access key is needed in GitHub. OIDC access is limited to
this public repository's `main` branch. Keep the bucket private and grant
access only to your own AWS identity.

## Input locations

Upload the files directly to these exact object keys in your private bucket:

```text
s3://<BUCKET>/smo-ios/inputs/base.nsp          # or base.xci, exactly one
s3://<BUCKET>/smo-ios/inputs/update-1.4.1.nsp
s3://<BUCKET>/smo-ios/inputs/prod.keys
```

The update must be the actual 1.4.1 package (`v393216`). The build rejects
other versions or mismatched modules. Keep the input directory limited to the
single base game, update and your own keys. Never commit, attach to an issue,
or add these files to a GitHub Action artifact/cache.

## Run and retrieve

After the variables, secret, and three input objects are in place, open the
fork's **Actions → Private unsigned IPA → Run workflow** and run it from
`main`. The workflow pins the `iphone-14-pro-max` preset (2796 × 1290
landscape), bundle ID `com.odyssey.ios`, frame generation off, FPS display on,
and leaves iCloud disabled. It does not sign, install, or launch the app.

For run `<RUN_ID>`, the private output objects are:

```text
s3://<BUCKET>/smo-ios/runs/<RUN_ID>/SuperMarioOdyssey-iphone-14-pro-max-unsigned.ipa
s3://<BUCKET>/smo-ios/runs/<RUN_ID>/receipt.txt
s3://<BUCKET>/smo-ios/runs/<RUN_ID>/build.log
```

Use your AWS console or authenticated AWS CLI to retrieve the IPA. The public
Actions run only reports generic success/failure; it does not print input data,
private build logs, the IPA hash or a download URL. Verify the IPA and receipt
after retrieval. The build workflow checks the ZIP, app metadata, arm64
executable, game RomFS and shader bundle, then records the size and SHA-256 in
the private receipt. This is build validation only; physical-device gameplay
is not tested.

The public fork's source-check workflow remains separate. Game-bearing work
is confined to the manually dispatched build job's temporary runner storage
and private S3 prefixes.
