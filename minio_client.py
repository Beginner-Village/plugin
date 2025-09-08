from minio import Minio
from datetime import timedelta

# 创建 MinIO 客户端
client = Minio(
    "10.10.10.224:9000",
    access_key="minioadmin",
    secret_key="minioadmin123",
    secure=False
)

# 生成签名 URL（有效期为 1 小时）- 用于下载
url = client.presigned_get_object("cozeplugin", "hiagent_plugin_maths-0.2.1-py3-none-any.whl", expires=timedelta(hours=1))
print("Download URL:", url)