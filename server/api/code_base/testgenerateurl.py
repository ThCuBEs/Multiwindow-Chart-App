MAP = {
    "foo" :{
        "nr" : "eins",
        "wert":"foo"
    },
    "bar":{
        "nr":"zwei",
        "wert":"bar"
    }
}


def map_routing(model_name):
    model = MAP.get(model_name)

    nr = model.get("nr")
    wert = model.get("wert")
    konst = model.get("konst")

    print("nr: ", nr)
    print("wert: ", wert)
    print("konst: ", konst)

map_routing("bar")