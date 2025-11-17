#!/Library/Frameworks/Python.framework/Versions/3.6/bin/python3.6

# !-*-coding=utf-8-*-

from mhcbg.libs.CObject import CObject


class mhcbgModel(object):
    table = "accountpricedetail"

    """
    插入账号数据到数据库
    """
    def insertOne(self):
        # 转义单引号和反斜杠，防止SQL注入
        role_detail = str(self.roleDetail).replace("'", "\\'").replace("\\", "\\\\")
        link_dir = str(self.linkDir).replace("'", "\\'").replace("\\", "\\\\")
        
        sql = "insert into " + mhcbgModel.table + " (`roleDetail`, `linkDir`) values ('%s', '%s')" % (
            role_detail,
            link_dir
        )
        
        res = CObject.query(sql)
        
        return res

