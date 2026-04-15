import hashlib


def create_MD5(data, usedforsecurity=False):
    """创建 MD5 哈希
    
    Args:
        data: 要加密的数据
        usedforsecurity: 是否用于安全目的，默认为 False
    
    Returns:
        str: MD5 哈希值
    """
    zt_pwd = hashlib.md5(usedforsecurity=usedforsecurity)
    zt_pwd.update(data.encode(encoding='utf-8'))
    return zt_pwd.hexdigest()



# if __name__ == '__main__':
#     print(MD5_login("aaa"))
