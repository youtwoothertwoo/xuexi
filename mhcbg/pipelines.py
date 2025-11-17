# -*- coding: utf-8 -*-

# Define your item pipelines here
#
# Don't forget to add your pipeline to the ITEM_PIPELINES setting
# See: https://doc.scrapy.org/en/latest/topics/item-pipeline.html


import scrapy, logging, json

from scrapy.pipelines.images import ImagesPipeline
from mhcbg.models.mhcbgModel import mhcbgModel

class mhcbgImgDownloadPipeline(ImagesPipeline):

    logger = logging.getLogger()

    def get_media_requests(self, item, info):

        img_url = item["image_urls"]

        for url in img_url:

            yield scrapy.Request(url)

    def item_completed(self, results, item, info):

        self.logger.info(results)


class mhcbgDatabasePipeline(object):
    """
    将账号数据存储到数据库的Pipeline
    """
    
    logger = logging.getLogger()
    
    def process_item(self, item, spider):
        # 只处理 mhCbgAccountItem 类型的数据
        if 'linkAddr' in item:
            try:
                # 直接使用原始数据，不做处理
                role_detail = ""
                
                # 优先使用 accountInfo（解密后的原始数据）
                if item.get("accountInfo"):
                    role_detail = str(item.get("accountInfo", ""))
                # 如果没有 accountInfo，使用 otherInfo
                elif item.get("otherInfo"):
                    role_detail = str(item.get("otherInfo", ""))
                
                # 限制长度不超过300字符
                if len(role_detail) > 300:
                    role_detail = role_detail[:297] + "..."
                
                # 创建数据库模型对象
                db_model = mhcbgModel()
                db_model.roleDetail = role_detail
                db_model.linkDir = item.get("linkAddr", "")
                
                # 插入数据库
                result = db_model.insertOne()
                
                if result:
                    self.logger.info("成功存储账号数据到数据库: {}".format(item.get("linkAddr", "")))
                else:
                    self.logger.error("存储账号数据失败: {}".format(item.get("linkAddr", "")))
                    
            except Exception as e:
                self.logger.error("存储数据时发生错误: {}, 数据: {}".format(str(e), item))
        
        return item

