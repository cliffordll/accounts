from fastapi import Request

def set_headers(reqs: Request, headers: dict):
    # headers = dict(reqs.scope['headers'])
    # print("set_header", reqs.scope['headers'])

    reqs.scope['headers'] = [(k,v) for k,v in headers.items()]
    # print("set_header", reqs.scope['headers'])

def get_headers(reqs: Request):
    headers = dict(reqs.scope['headers'])
    # print("get_headers", headers)
    return headers

def get_scope(reqs: Request):
    return reqs.scope