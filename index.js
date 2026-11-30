const crawlBtn = document.getElementById("crawlBtn")
const searchBtn = document.getElementById("searchBtn")
const resultCount = document.getElementById("resultCount")
const resultList = document.getElementById("resultList")
const queryInput = document.getElementById("queryInput")

async function crawl() {
    crawlBtn.textContent = "Crawling...";
    try {
        const res = await fetch("http://127.0.0.1:5000/api/crawl", {
            method: "POST"
        })
        crawlBtn.textContent = "Done!"
    }
    catch(err) {
        crawlBtn.textContent = "Something went wrong with the crawl"
    }
    finally {
        setTimeout(() => {
            crawlBtn.textContent = "Crawl"
        }, 5000)
    }
}

async function search(query) {
    searchBtn.textContent = "Searching...";
    try {
        const res = await fetch(`http://127.0.0.1:5000/api/search?query=${query}`)
        const data = await res.json()
        updateResults(data)
    }
    catch(err) {
        updateResults([])
        resultList.textContent = "Something went wrong with the search"
    }
    finally {
        searchBtn.textContent = "Search"
    }
}

function updateResults(results) {
    const resultElements = results.map((result, i) => {
        console.log(result)
        const li = document.createElement("li")

        const div = document.createElement("div")
        const a = document.createElement("a")
        a.href=result.url
        a.textContent=`${i + 1} ${result.facultyName}`
        a.className="professor"
        div.append(a)
        li.append(div)

        const p = document.createElement("p")
        p.textContent = result.snippet
        li.append(p)

        return li
    })
    
    while (resultList.firstChild) {
        resultList.removeChild(resultList.firstChild)
    }

    resultCount.textContent = `${results.length} results`
    resultList.append(...resultElements)
}

crawlBtn.addEventListener("click", () => {
    crawl()
})
searchBtn.addEventListener("click", () => {
    const query = queryInput.value;
    search(query)
})