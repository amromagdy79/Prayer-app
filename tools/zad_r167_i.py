"""Part of r167-r178. Loaded by tools/zad_r167_r175_all.py; each patch asserts its own anchors."""
import base64, json, lzma

_PACKED = (
    "/Td6WFoAAATm1rRGAgAhARwAAAAQz1jM4AWsAu5dAC3ghPRhMV9LuKke/yR8FBqYsv07oRipq2uysmDljqSgXSLGzwv5yzk1SLJu"
    "L3btPUGgwyKWUYZttSFTK722CiAFxVDnT9ixzK60eGCbKY/CrYRPCftA8nZKjfRVYqF3/mPLk3NaXtZExz/gOBTABcUcxRZlFK7A"
    "3Gr/eCuSYhInRoXWo5RFc3n1+DmNQVz165Ncp6nNEZgEpCNkayAMIeGazZ8/UskH0uirrwFW+okWuBbhGC9mUt7JjVwQ2gwOf1ak"
    "wF+74i/Lb5eOQqbmxqy4HvrYpNpXSVhNCnK8R7nyoAJ2JFuPKPbiQMb2z4oYjZoaQTVHTxQwb21XBRsSng54FTPLus68E4p9WbPR"
    "NXIiTzyvS5hbugj/4jhmZhw8Ofzz1uWg8Y8/70313FEHzcTcvmKnI9AXunsDIPMkD/dsnP7ZSUjKM+bHOvSBT+SKzy20GAP8FTH4"
    "C8X4zTztCalMbhQ2X3BxfL4SKcXsidopaOa0NdM9N7929Awv8RnfRfyaH+aSMlx4wmioQbDH91f1lVHu0o+ZxxaGT6N5IwaXoCE4"
    "0Kpb/ccpTi0HPMxD0Xjnhy5USidQ+7b9a2Rfph0rJT5QKLhK9ZKw2bEhP7BxOK+I9CDdKsy3WS8lWdLW3wBSFKNORaw3EiIGx/pc"
    "bgyPgJzQ+t6uGt8FlcmwLkC6sk8+OKupBtE8ORts6K/R5NV367wTjOOY6ltiGNFTUbij5KuYP5RkHrQGIOpLuDvM5ybZcG5oVqR8"
    "BGZdYmsK8YoxrW2LdVmFffYrkFtWj9jpgT7yrRwidTC1Yqo5XKKsd8JK2eeeQXluDTydGG8A/hmdSnY1iXUK4jbC1Ij+GdmHeFFq"
    "Nd71XCRP+DOwyesocTapVmGitqAG3k4DY/scSj3dMIB3YSrBq+365p7SOFPJ4wiDODYesaCkLxM8BbkqaDASoRzKWvf2hvTKm+oy"
    "KcDB98BqajbsHxdOCf3WkeFJI+7X2kDhe1WKsV0zZQAAAFxXQqJzLgecAAGKBq0LAAD6OGpAscRn+wIAAAAABFla"
)
_ITEMS.extend(json.loads(lzma.decompress(base64.b64decode(_PACKED)).decode("utf-8")))
