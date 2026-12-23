# S3 Access Denied Errors

This runbook covers AccessDenied (403) errors when reading from or writing to S3, from scripts, Airflow tasks, Spark jobs or Snowflake external stages. Almost every S3 access problem comes down to one question: which identity is making the request, and does every policy in the path allow it?

## Step one: find out who is calling

Before changing any policy, confirm the identity making the request. Run aws sts get-caller-identity from the same environment as the failing job. The result is often not the role you expected. For example, an Airflow task may use the role from its AWS connection, not the role you tested with on your laptop. Check the AWS connection configured in Airflow, the instance profile on EMR, or the service account role on Kubernetes.

## IAM policy missing an action or using the wrong resource

The role needs the right actions on the right resources. Reading objects needs s3:GetObject on the object path, written as the bucket ARN followed by /_. Listing needs s3:ListBucket on the bucket ARN itself, without /_. Mixing these up is the most common mistake: ListBucket on bucket/\* or GetObject on the bucket alone will both be denied. Writing needs s3:PutObject on the object path. Note that if a role lacks s3:ListBucket, asking for an object that does not exist returns 403 instead of 404, which can make a missing file look like a permission problem.

## Bucket policy with an explicit deny

An explicit deny in the bucket policy always wins over any allow. Open the bucket policy and look for Deny statements. Common ones require HTTPS using the aws:SecureTransport condition, or only allow access through a specific VPC endpoint using aws:sourceVpce. If your job runs outside that VPC, or uses plain HTTP, it will be denied even with a perfect IAM policy.

## KMS encrypted objects

If the bucket uses SSE-KMS encryption, reading needs kms:Decrypt and writing needs kms:GenerateDataKey on the KMS key. Both the role's IAM policy and the key policy must allow it. The error message may still mention S3, even though the real problem is the KMS key. Check the bucket's default encryption settings to find which key is used.

## Cross-account access

When the bucket is in a different AWS account, both sides must allow the request. The bucket policy in the bucket's account must allow the role from the other account, and the role's IAM policy in its own account must allow the S3 actions. Also check object ownership. With the bucket owner enforced setting, the bucket owner owns all objects, which avoids many older cross-account problems.

## Snowflake external stage access denied

If a Snowflake stage or COPY command gets access denied, the problem is usually the storage integration trust setup. Run DESC INTEGRATION on the storage integration and note STORAGE_AWS_IAM_USER_ARN and STORAGE_AWS_EXTERNAL_ID. Both must appear in the trust policy of the AWS role the integration uses. Also confirm the S3 path in the stage is listed in STORAGE_ALLOWED_LOCATIONS.

## Debugging tools

Use the IAM Policy Simulator to test a role against a specific action and resource. Search CloudTrail for events with errorCode AccessDenied to see the exact identity, action and resource that was denied.
