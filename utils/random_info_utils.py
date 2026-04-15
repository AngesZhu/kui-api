#!/usr/bin/env python
# -*- coding: utf-8 -*-
# @Time    : 2023/5/16 09:46
# @Author  : AngesZhu
# @File    : random_info_utils.py
# @Desc    : 随机方法

import secrets


def GetCode(n=6, alpha=True):
    """
    @desc: 生成验证码方法
    :param n: 验证码位数，默认 6 位
    :param alpha: 验证码类型，True 为数字字母混合验证码，False 为纯数字验证码，默认为数字字母混合验证码
    :return: 返回生成的验证码
    """
    s = ''  # 创建字符串变量，存储生成的验证码
    for i in range(n):  # 通过 for 循环控制验证码位数
        if alpha:  # 需要字母验证码，不用传参，如果不需要字母的，关键字 alpha=False
            # 使用安全的随机数生成器
            num = secrets.choice([secrets.randbelow(10), chr(65 + secrets.randbelow(26)), chr(97 + secrets.randbelow(26))])
        else:
            num = secrets.randbelow(10)
        s = s + str(num)
    return s
