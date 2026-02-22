from flask import Flask, render_template, request, redirect, url_for
import boto3
import os
import uuid
from werkzeug.utils import secure_filename
from dotenv import load_dotenv

app = Flask(__name__)

load_dotenv()

# CONFIG
S3_BUCKET = "cloud-video-streaming-mimoza"
CLOUDFRONT_URL = "https://d11ahg4ajfbnd4.cloudfront.net"

# AWS client (uses .env values)
s3 = boto3.client(
    "s3",
    aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID"),
    aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY"),
    region_name=os.getenv("AWS_REGION")
)

@app.route("/")
def landing():
    return render_template("landing.html")

@app.route("/home")
def home():
    return render_template("index.html")

@app.route("/upload", methods=["GET", "POST"])
def upload():
    if request.method == "POST":
        file = request.files["video"]
        if file:
            filename = secure_filename(file.filename)
            unique_name = f"{uuid.uuid4()}_{filename}"

            s3.upload_fileobj(
                file,
                S3_BUCKET,
                f"videos/{unique_name}",
                ExtraArgs={
                    "ContentType": file.content_type,
                    "CacheControl": "no-cache"
                }
            )

            return redirect(url_for("videos"))

    return render_template("upload.html")

@app.route("/videos")
def videos():
    response = s3.list_objects_v2(
        Bucket=S3_BUCKET,
        Prefix="videos/"
    )

    video_urls = []
    if "Contents" in response:
        for obj in response["Contents"]:
            if obj["Key"] != "videos/":
                video_urls.append(f"{CLOUDFRONT_URL}/{obj['Key']}")

    return render_template("videos.html", videos=video_urls)

if __name__ == "__main__":
    app.run(debug=True)

