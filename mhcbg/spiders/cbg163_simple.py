# -*- coding: utf-8 -*-
"""
简化版爬虫 - 只进行数据爬取，不进行价格计算
"""
import scrapy, json, re, time, base64
from mhcbg.items import mhCbgAccountItem


class Cbg163SimpleSpider(scrapy.Spider):
    name = 'cbg163_simple'
    allowed_domains = ['xyq.cbg.163.com']
    fileHandle = ""
    
    def start_requests(self):
        """爬虫启动入口"""
        print("start crawler", time.time())
        timeNowStr = time.localtime(time.time())
        filename = "log/crawlerLog_" + str(timeNowStr.tm_year) + "_" + str(timeNowStr.tm_mon) + "_" + str(timeNowStr.tm_mday) + ".log"
        self.fileHandle = open(filename, "a")
        
        # Cookie配置
        cookie_string = '__snaker__id=PLs0eyMC7lufxi8M; return_url=; login_id=17731721-c5d9-11f0-b357-36e3a61707bc; _flow_group_v2=g27; fingerprint=oyaee5myhpl68wd5; recommend_typeids=1,2,3,4; recommend_url=https://xyq.cbg.163.com/cgi-bin/query.py?act=recommend_search&recommend_type=1; hb_MA-B480-7AA0C2ACD2CD_source=xyq.cbg.163.com; gdxidpyhxdE=fTS2ndKhN%2BM8BQSqM%2FokcOWiDXhA3mGYLtNh%2B%2FRa%2BgVzk10sj7pty%2FPIOsQqxu5OhuAxKKnG7rkte6Vxy9LJBoTEetjOEPBRXfSZqCD9HxYCzlyXzHh1iasUSOw1QEUYjyGB%2BbfIZqHe5%5CoG6xaYDWjQ787IMhU%2Fb0rl1UeyuTvACiJh%3A1763479970556; remind_offsale=1; _external_mark=direct; __session__=1; unpaid_order_num=0; unpaid_order_price_total=0.00; alert_msg_flag=1; area_id=48; urs_share_login_token=cXE0MTMxNzYxNTgwQDE2My5jb20kMWM5N2FkOThjYWM5MTBhMTJmM2Q1N2VhMWE5MDUwZTM=; NTES_P_UTID=7NMhqkAWv9VzivOTdbkViFjwlXGmm8Ra|1763614453; is_log_active_stat=1; transmit_info=%7B%22time%22%3A1763619359957%2C%22bs%22%3A%7B%22ticket_id%22%3A%2200_17147_1763619359957%22%2C%22bd_id%22%3A%7B%7D%7D%7D; no_login_mark=1; cbg_qrcode=v2.s.hir5qQfvEfwHXAHmPy7lauLQl4tosavNRlPPy4tKK7U0wHJ1; NTES_YD_SESS=eTqDewRCNoYd0x4rVK2qz5po9_bkQEok77un5e6Pv.Ctd3GbdnHABwJ9lVtf3XZtvkjlU0vND2cduAYV_l9gY6qcta9Or13IYDaqE7Ulq_ZuV.iITu1oYUrqA9UYQgy6NNx7htwObEH7TYz0nKFdDa6Y86m.J1z6WGD4HtXOOs7Zjr8d9hiUGomLVyh8P6Qz6QbK0TJP3Sv12wIulakpQLsaG0388HKbCHB9.mtfTSoQ4; NTES_YD_PASSPORT=6UJOmWSWjoLCpatTWa8cH1oFTepIhuQhZhIw2CCFH4p2rOhUrIJ5LfKkRdvgOGEvViXRWuVtNoFvmoqJTEdA61UgOZAi6yIUKIRoA.g8zFe01gnIGLWzCTCh25IUkbPm1iJNNMs8HQULBkhNt9FLawb89.1iliQYsA7WPHBhg5wZ5q7fc7jXv1xf318F2cbKfiGb9TLhbymtSu_P9ICmZ9_XM; S_INFO=1763619659|0|0&60##|15167832187; P_INFO=15167832187|1763619659|0|cbg|00&99|zhj&1763550421&cbg#zhj&330300#10#0#0|&0|null|15167832187; sid=v2.s.au0lGIvBv5eZ8VkzIu0DSe_nrU6c8oD8f7LG-z6uFgVt6uQX; last_login_roleid=00120251023212741_015902qbi6ly6b; login_user_nickname=%25E6%2597%25A0%25E5%2590%258D%25E5%25B0%2591%25E4%25BE%25A0; is_user_login=1; login_user_icon=10; login_user_roleid=00120251023212741_015902qbi6ly6b; login_user_level=0; login_user_urs=yd.bbdbb39012684df9b@163.com; login_user_school=None; new_msg_num=2; last_login_role_serverid=159; wallet_data=%7B%22is_locked%22%3A%20false%2C%20%22checking_balance%22%3A%200%2C%20%22balance%22%3A%200%2C%20%22is_pay_freeze%22%3A%20%220%22%2C%20%22free_balance%22%3A%200%7D; last_login_serverid=159; reco_sid=eSS84jQTx9tHk36V67FmpbzzfzD1iD-gB31DELvo; trace_session_id=019A9FEE-CAC7-CFAF-8AA2-B46C5784A3F3'
        
        # 将Cookie字符串转换为字典
        cookies = {}
        for cookie in cookie_string.split(';'):
            if '=' in cookie:
                key, value = cookie.strip().split('=', 1)
                cookies[key] = value
        
        # 爬取页数配置（可修改）
        nowPage = 1
        maxPage = 1  # 最大爬取页数，可根据需要修改
        
        while nowPage <= maxPage:
            timestamp = int(time.time() * 1000)  # 动态生成时间戳
            
            # 将长URL拆分为多行，提高可读性
            reqUrl = (
                f"https://recommd.xyq.cbg.163.com/cgi-bin/recommend.py?"
                f"callback=Request.JSONP.request_map.request_0"
                f"&_={timestamp}"
                f"&act=recommd_by_role"
                f"&count=15"
                f"&search_type=overall_search_role"
                f"&view_loc=overall_search"
                f"&page={nowPage}"
            )
            nowRequest = scrapy.Request(reqUrl, self.parse, cookies=cookies)
            nowRequest.meta["url"] = reqUrl
            nowRequest.meta["page"] = nowPage
            nowRequest.meta["again"] = 0
            yield nowRequest
            nowPage += 1
    
    def parse(self, response):
        """解析账号列表页面"""
        if response.meta["again"] == 0:
            self.fileHandle.writelines("开始解析第" + str(response.meta["page"]) + "页数据\r\n")
            self.fileHandle.flush()
        else:
            self.fileHandle.writelines("重新开始解析第" + str(response.meta["page"]) + "页数据\r\n")
            self.fileHandle.flush()
        
        content = response.text
        print(f"响应内容长度: {len(content)}")
        
        # 正则提取JSON数据
        con = re.findall(r'{.*}', content)
        print(f"正则匹配结果数量: {len(con)}")
        
        if con:
            try:
                contentDict = json.loads(con[0])
                
                # 检查错误信息
                if 'msg' in contentDict:
                    print(f"错误信息: {contentDict['msg']}")
                if 'status_code' in contentDict:
                    print(f"状态码: {contentDict['status_code']}")
                
                # 获取账号列表
                allAccount = contentDict.get("equip_list", False)
                
                if allAccount and len(allAccount) > 0:
                    print(f"开始解析第{response.meta['page']}页数据，共{len(allAccount)}个账号")
                    
                    for everyAccount in allAccount:
                        accountItem = mhCbgAccountItem()
                        
                        # 提取基础信息
                        accountItem["basicPrice"] = 0  # 简化版不计算价格
                        accountItem["salePrice"] = everyAccount.get("price_int", 0) / 100  # 账号售价
                        accountItem["serverId"] = everyAccount.get("serverid", 0)  # 服务器ID
                        accountItem["accountId"] = everyAccount.get("seller_roleid", 0)  # 角色ID
                        accountItem["linkAddr"] = "https://xyq.cbg.163.com/equip?s=" + str(accountItem["serverId"]) + "&eid=" + str(everyAccount.get("eid", 0))
                        
                        # 初始化其他字段
                        accountItem["shenqiPrice"] = 0
                        accountItem["xiangruiPrice"] = 0
                        accountItem["jinyiPrice"] = 0
                        accountItem["qiangzhuangshensuPrice"] = 0
                        accountItem["summonPrice"] = 0
                        accountItem["summonNum"] = 0
                        accountItem["summonPriceAndDetail"] = ""
                        accountItem["beforeSummonNum"] = 0
                        
                        # 提取账号详细信息（原始数据，不解密）
                        accountInfo = everyAccount.get("desc", False)
                        otherInfo = everyAccount.get("other_info", False)
                        
                        # 如果有详细信息，可以保存原始数据或简单解析
                        if accountInfo:
                            # 可以选择解密或保存原始数据
                            try:
                                accountInfo = self.newDecode(accountInfo)
                                accountItem["accountInfo"] = accountInfo  # 保存解密后的原始信息
                            except:
                                accountItem["accountInfo"] = accountInfo  # 保存原始加密信息
                        
                        if otherInfo:
                            try:
                                otherInfo = self.newDecode(otherInfo)
                                accountItem["otherInfo"] = otherInfo
                            except:
                                accountItem["otherInfo"] = otherInfo
                        
                        # 直接yield数据，不进行复杂的价格计算
                        yield accountItem
                else:
                    print(f"第{response.meta['page']}页没有账号数据")
                    
            except json.JSONDecodeError as e:
                print(f"JSON解析错误: {e}")
                self.fileHandle.writelines(f"JSON解析错误: {str(e)}\r\n")
                self.fileHandle.flush()
        else:
            # 如果没有获取到数据，重试
            print("未获取到数据，准备重试...")
            requestAgain = scrapy.Request(response.meta["url"], self.parse, cookies=response.request.cookies)
            requestAgain.meta["again"] = 1
            requestAgain.meta["url"] = response.meta["url"]
            requestAgain.meta["page"] = response.meta["page"]
            yield requestAgain
    
    def newDecode(self, string):
        """解密网易加密的账号信息"""
        try:
            a, b = string.strip('@').split('@')
            b, p, idx = base64.b64decode(b).decode("unicode_escape")[1:-1], '', 0
            for i in b:
                q = ord(a[idx % len(a)])
                idx += 1
                p += chr(ord(i) ^ q)
            return p
        except Exception as e:
            print(f"解密失败: {e}")
            return string  # 解密失败返回原始字符串

