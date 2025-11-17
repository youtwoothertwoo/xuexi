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
        cookie_string = 'return_url=https%3A//xyq.cbg.163.com/cgi-bin/xyq_overall_search.py%3Fact%3Dshow_search_role_form; login_id=024cbbeb-c387-11f0-996c-8e3de55dda4a; _flow_group_v2=g27; _external_mark=www.bing.com; fingerprint=oyaee5myhpl68wd5; __session__=1; no_login_mark=1; trace_session_id=019A90B6-5567-59A9-3B41-F555466F5DE6; area_id=1; cbg_qrcode=v2.s.haqZAYiUVCYx-KXid-cEtGiaBr4ZCYN9frsjXA2eI2B94x_T; NTES_YD_SESS=wMYz4Xj8XO1B_dSHoLFJPcAkw6UHFtfrTiN9Xw5MB1Qx68YH69PjrGS.OLxh8g0xBcfOJDBqzU26NjnLmO._n5V2x3.yeb8knz3VuiJOVm0NL1FktNbWnJeVj.JnR_s5qqdipxGyHuPitnvD9Co6z3gB3tQRJXrfWX8aklh.kczm4u0ykJqd6Du8xUEFdUUp8vTKBQXwE6z1BKZdzizoHFC3YD8EEPCHQPr.17xht4WRl; NTES_YD_PASSPORT=u8KBtPC9MQSoAIKmoXlIOn_NpgdPWTWkiBetYcchm1rYsHBnse9N0vkwUEOVHxKOZfqUICZ3QphOApR9aKEDugnVHJDfuPenkeUpDXVWlhTSgV6ex0IlcacBYNenw_7Agf9QQiMWm2n0TYVrNMDA8UTfl17zsWv2RZhXeKgdAWhUvZ0oStMo00fbYF5kTnbnWfx_5a0B_PA3.CL75ecAJ5Lqi; S_INFO=1763364489|0|0&60##|15167832187; P_INFO=15167832187|1763364489|0|cbg|00&99|zhj&1761622782&cbg#zhj&330300#10#0#0|&0||15167832187; sid=v2.s.mfM8BQUsc2P_lGccIaHgVx0uLuP5W5JP7Ew6jvlKjX6RUVww; last_login_roleid=00120251023212741_015902qbi6ly6b; login_user_nickname=%25E6%2597%25A0%25E5%2590%258D%25E5%25B0%2591%25E4%25BE%25A0; is_user_login=1; login_user_icon=10; login_user_roleid=00120251023212741_015902qbi6ly6b; login_user_level=0; login_user_urs=yd.bbdbb39012684df9b@163.com; login_user_school=None; new_msg_num=1; offsale_num=0; unpaid_order_num=0; unpaid_order_price_total=0.00; last_login_role_serverid=159; wallet_data=%7B%22is_locked%22%3A%20false%2C%20%22checking_balance%22%3A%200%2C%20%22balance%22%3A%200%2C%20%22is_pay_freeze%22%3A%20%220%22%2C%20%22free_balance%22%3A%200%7D; recommend_typeids=1,2,3,4; recommend_url=https://xyq.cbg.163.com/cgi-bin/query.py?act=recommend_search&recommend_type=1; last_login_serverid=159; remind_offsale=1; alert_msg_flag=1'
        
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
            reqUrl = "https://recommd.xyq.cbg.163.com/cgi-bin/recommend.py?callback=Request.JSONP.request_map.request_0&_=1539830579182&level_min=109&level_max=109&expt_gongji=17&expt_fangyu=17&expt_fashu=17&expt_kangfa=17&bb_expt_gongji=17&bb_expt_fangyu=17&bb_expt_fashu=17&bb_expt_kangfa=17&act=recommd_by_role&count=30&search_type=overall_search_role&view_loc=overall_search&page="+str(nowPage)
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
                        accountItem["serverId"] = everyAccount.get("server_id", 0)  # 服务器ID
                        accountItem["accountId"] = everyAccount.get("seller_roleid", 0)  # 角色ID
                        accountItem["linkAddr"] = "https://xyq.cbg.163.com/equip?s=" + str(accountItem["serverId"]) + "&eid=" + str(everyAccount.get("eid", 0)) + "&o&equip_refer=1"
                        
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

