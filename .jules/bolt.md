## 2026-07-24 - API Response Image Encoding Optimization
**Learning:** Returning massive uncompressed or lossless base64 encoded photographs in JSON payloads from the API causes slow response times and high bandwidth usage. While line-art (edges/contours) compresses well with PNG, the original photographs do not.
**Action:** When returning base64 photographs from backend to frontend, prefer `cv2.imencode('.webp')` or `.jpg` over `.png` to drastically reduce API response size. Use lossless formats (like PNG) only for line-art/sparse data where lossy compression introduces artifacts.
