from fastmcp import FastMCP

app = FastMCP("math")

@app.tool()
def add(a: int, b: int):
    return a + b

if __name__ == "__main__":
    app.run()
