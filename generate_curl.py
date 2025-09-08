from minio import Minio
from datetime import timedelta
import json

# 创建 MinIO 客户端
client = Minio(
    "10.10.10.224:9000",
    access_key="minioadmin",
    secret_key="minioadmin123",
    secure=False
)

whl='hiagent_plugin_mojiweather-0.2.1-py3-none-any.whl'
# 生成签名 URL（有效期为 1 小时）- 用于下载
url = client.presigned_get_object("cozeplugin", whl, expires=timedelta(hours=1))

# 构建curl命令
data = {
    "uri": url,
    "filename": whl,
    "force": True
}

curl_cmd = f'''curl -X POST "http://10.10.10.224:8500/v1/InstallPackage" \\
  -H "Content-Type: application/json" \\
  -d '{json.dumps(data)}' '''

print("执行以下curl命令:")
print(curl_cmd)