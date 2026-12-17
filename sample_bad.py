import os
import sys
import json


def add_item(item, items=[]):
    unused = 5
    try:
        items.append(item)
    except:
        pass
    return items


class Cart:
    def total(self, prices):
        t = 0
        for p in prices:
            if p > 0:
                for q in [p]:
                    if q:
                        if q > 1:
                            t += q
        return t


print(sys.argv, json.dumps({}))
