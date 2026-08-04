from config.mode import MODE

def place(executor, **kwargs):
    if MODE == "PAPER":
        return executor.paper(**kwargs)
    return executor.live(**kwargs)
