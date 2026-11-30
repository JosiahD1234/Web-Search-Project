const crawlBtn = document.getElementById("crawlBtn")
const searchBtn = document.getElementById("searchBtn")
const resultCount = document.getElementById("resultCount")
const resultList = document.getElementById("resultList")
const queryInput = document.getElementById("queryInput")
const previousPageBtn = document.getElementById("previousPageBtn")
const pageIndicator = document.getElementById("pageIndicator")
const nextPageBtn = document.getElementById("nextPageBtn")
const pageSize = 5
let currentQuery = ""
let currentPage = 1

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

async function search(query, page = 1) {
    searchBtn.textContent = "Searching...";
    searchBtn.disabled = true
    previousPageBtn.disabled = true
    nextPageBtn.disabled = true
    try {
        const params = new URLSearchParams({ query, page: String(page) })
        const res = await fetch(`http://127.0.0.1:5000/api/search?${params}`)
        if (!res.ok) {
            throw new Error()
        }
        const data = await res.json()
        if (page > currentPage && data.length === 0) {
            previousPageBtn.disabled = currentPage <= 1
            return
        }
        currentQuery = query
        currentPage = page
        updateResults(data, page)
    }
    catch(err) {
        updateResults([])
        resultList.textContent = "Something went wrong with the search"
    }
    finally {
        searchBtn.textContent = "Search"
        searchBtn.disabled = false
    }
}

function updateResults(results, page = currentPage) {
    const resultElements = results.map((result, i) => {
        const li = document.createElement("li")

        const div = document.createElement("div")
        const a = document.createElement("a")
        a.href=result.url
        a.textContent=`${(page - 1) * pageSize + i + 1} ${result.facultyName}`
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
    previousPageBtn.disabled = page <= 1
    nextPageBtn.disabled = results.length < pageSize
    pageIndicator.textContent = page
}

crawlBtn.addEventListener("click", () => {
    crawl()
})
searchBtn.addEventListener("click", () => {
    const query = queryInput.value;
    search(query, 1)
})
previousPageBtn.addEventListener("click", () => {
    search(currentQuery, currentPage - 1)
})
nextPageBtn.addEventListener("click", () => {
    search(currentQuery, currentPage + 1)
})