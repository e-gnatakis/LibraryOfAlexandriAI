// Optional end-to-end check. Serve the repository root locally before running.
const { chromium } = require("playwright-core");
const assert = require("node:assert/strict");
const { discoveries } = require("../registry/discoveries.json");
const { entities } = require("../registry/entities.json");
const { relations } = require("../registry/relations.json");
const { repositories } = require("../registry/repositories.json");

async function check(browser, width) {
  const page = await browser.newPage({ viewport: { width, height: 860 } });
  page.setDefaultTimeout(5000);
  const errors = [];
  page.on("pageerror", (e) => errors.push(e.message));
  await page.goto("http://127.0.0.1:8039/web/");
  const rows = page.locator(".result-item");
  await rows.first().waitFor();
  assert.equal(await rows.count(), entities.length + discoveries.length);
  const filter = page.getByLabel("Record type");
  await filter.selectOption("repository");
  assert.equal(await rows.count(), repositories.length);
  await filter.selectOption("discovery");
  assert.equal(await rows.count(), discoveries.length);
  const counts = [];
  let quotes = 0;
  for (const d of discoveries) {
    const claim = entities.find((e) => e.discovery_id === d.id);
    const button = page.locator('[data-record-id="' + d.id + '"]');
    await button.focus();
    await button.press("Enter");
    assert.equal(await page.locator(".detail-id").innerText(), d.id);
    assert.equal(
      await page.evaluate(() => document.activeElement.id),
      "detail-content",
    );
    if (d.assessment.author_claim === "comparison_target") {
      const expected = d.id === "exp019-qmaps" ? "ACCEPTED" : "REJECTED";
      assert.equal(await page.getByText("Equality test · " + expected, { exact: true }).count(), 1);
    }
    if (d.id === "noaa-marine-co2-decade-contrast") {
      const auxiliary = page.getByRole("heading", { name: "Auxiliary evidence · archived finite checks" });
      await auxiliary.waitFor();
      assert.equal(await page.getByText("0 canonical verification records for this claim", {exact:true}).count(),1);
      assert.equal(await page.getByText("Synthetic off-by-one control", {exact:true}).count(),1);
      assert.equal(await page.getByText("REJECTED",{exact:true}).count(),1);
      assert.equal(await page.getByText("ACCEPTED",{exact:true}).count(),1);
      assert.equal(await page.getByText("53.878 ppm",{exact:true}).count(),1);
      assert.equal(await page.getByRole("link",{name:"Archive manifest"}).getAttribute("href"),
        "../experiments/finite-noaa/archive/manifest.json");
      assert.equal(await page.getByRole("link",{name:"Annual source CSV"}).getAttribute("href"),
        "../data/noaa-co2/co2_annmean_gl.csv");
      assert.equal(await page.locator(".aux-case").count(),2);
      await page.getByRole("button",{name:/Open claim/}).click();
      assert.equal(await page.locator(".detail-id").innerText(),claim.id);
      assert.equal(await page.evaluate(()=>document.activeElement.id),"detail-content");
      assert.equal(await page.getByText("Synthetic off-by-one control",{exact:true}).count(),1);
      await page.getByRole("button",{name:/Open discovery/}).click();
      if (process.env.SCREENSHOT_DIR) {
        await auxiliary.scrollIntoViewIfNeeded();
        await page.screenshot({path:process.env.SCREENSHOT_DIR+"/noaa-"+width+".png"});
      }
    }
    if (d.id === "palmer-penguin-sample-body-mass") {
      const auxiliary=page.getByRole("heading",{name:"Auxiliary evidence · archived rational checks"});
      await auxiliary.waitFor();
      assert.equal(await page.getByText("0 canonical verification records for this claim",{exact:true}).count(),1);
      assert.equal(await page.getByText("49250/73 g",{exact:true}).count(),1);
      assert.equal(await page.getByText("7000/17 g",{exact:true}).count(),1);
      assert.equal(await page.getByText("2848425/3538 g",{exact:true}).count(),1);
      assert.equal(await page.getByText("ACCEPTED",{exact:true}).count(),3);
      assert.equal(await page.getByText("REJECTED",{exact:true}).count(),1);
      assert.equal(await page.getByText("Synthetic Gentoo off-by-1/3538 g control",{exact:true}).count(),1);
      assert.equal(await page.getByRole("link",{name:"Archive manifest"}).getAttribute("href"),
        "../experiments/rational-palmer/archive/manifest.json");
      assert.equal(await page.getByRole("link",{name:"Raw sample CSV"}).getAttribute("href"),
        "../data/palmer-penguins/penguins_raw.csv");
      await page.getByRole("button",{name:/Open claim/}).click();
      assert.equal(await page.locator(".detail-id").innerText(),claim.id);
      assert.equal(await page.evaluate(()=>document.activeElement.id),"detail-content");
      assert.equal(await page.getByText("Synthetic Gentoo off-by-1/3538 g control",{exact:true}).count(),1);
      await page.getByRole("button",{name:/Open discovery/}).click();
      if (process.env.SCREENSHOT_DIR) {
        await auxiliary.scrollIntoViewIfNeeded();
        await page.screenshot({path:process.env.SCREENSHOT_DIR+"/palmer-"+width+".png"});
      }
    }
    const count = await page.locator(".relation-item").count();
    counts.push(count);
    assert.equal(
      count,
      relations.filter((r) => [r.subject, r.object].includes(claim.id)).length,
    );
    const expected = d.evidence.filter(
      (e) => e.locator?.type === "TextQuoteSelector",
    );
    assert.deepEqual(
      await page.locator("blockquote mark").allTextContents(),
      expected.map((e) => e.locator.exact),
    );
    quotes += expected.length;
    assert.equal(
      await page.evaluate(() => document.documentElement.scrollWidth),
      width,
    );
  }
  await page.getByRole("button", { name: /Open claim/ }).click();
  await page.getByRole("button", { name: /Open discovery/ }).click();
  await page.getByRole("link", { name: "Open in graph" }).click();
  await page.getByText("Inspect evidence and limitations").click();
  await page.locator(".detail-id").waitFor();
  assert.equal(
    await page.locator(".detail-id").innerText(),
    discoveries.at(-1).id,
  );
  for (const [mode, run] of [["basis", "50606046735"], ["bilinear", "50685170744"]]) {
    await page.locator('[data-record-id="alphatensor-4x4-f2-rank47"]').click();
    const id = "artifact-alphatensor-exp020-" + mode;
    await page.locator('.relation-item [data-entity-id="' + id + '"]').click();
    const link = page.getByRole("link", { name: /Open canonical source/ });
    assert.equal(
      await link.getAttribute("href"),
      "https://github.com/e-gnatakis/LibraryOfAlexandriAI/blob/main/experiments/exp020-lean/evidence/" +
        run + "/" + mode + "/project/Challenge.lean",
    );
  }
  await page.getByRole("searchbox").fill("____no_such_record____");
  assert.equal(await rows.count(), 0);
  assert.equal(await page.locator(".detail-id").count(), 0);
  assert.deepEqual(errors, []);
  console.log({ width, counts, quotes });
  await page.close();
}

(async () => {
  const browser = await chromium.launch({
    executablePath: process.env.CHROMIUM || undefined,
  });
  try {
    for (const width of [1280, 390, 320]) await check(browser, width);
    const page=await browser.newPage({viewport:{width:390,height:860}});
    await page.route("**/web/auxiliary-review.json",route=>route.fulfill({contentType:"application/json",body:"{}"}));
    await page.route("**/registry/verification-records.json",route=>route.abort());
    await page.goto("http://127.0.0.1:8039/web/?record=noaa-marine-co2-decade-contrast");
    await page.getByText("Auxiliary evidence snapshot unavailable; no result inferred.",{exact:true}).waitFor();
    assert.equal(await page.getByText("Canonical registry unavailable; no count inferred.",{exact:true}).count(),1);
    assert.equal(await page.locator(".aux-case").count(),0);
    await page.close();
    const forged=await browser.newPage({viewport:{width:390,height:860}});
    await forged.route("**/registry/verification-records.json", route=>route.fulfill({
      contentType:"application/json",body:JSON.stringify({schema_version:"0.1",last_updated:"2026-12-19",
        verification_records:[{claim:{reference:{kind:"library_entity",value:"claim-noaa-marine-co2-decade-contrast"}}}]})
    }));
    await forged.goto("http://127.0.0.1:8039/web/?record=noaa-marine-co2-decade-contrast");
    await forged.getByText("Canonical registry unavailable; no count inferred.",{exact:true}).waitFor();
    assert.equal(await forged.getByText("1 canonical verification records for this claim",{exact:true}).count(),0);
    assert.equal(await forged.getByText("Synthetic off-by-one control",{exact:true}).count(),1);
    await forged.close();
    const altered=await browser.newPage({viewport:{width:390,height:860}});
    await altered.route("**/web/palmer-auxiliary-review.json",route=>route.fulfill({contentType:"application/json",body:"{}"}));
    await altered.goto("http://127.0.0.1:8039/web/?record=palmer-penguin-sample-body-mass");
    await altered.getByText("Palmer auxiliary evidence snapshot unavailable; no result inferred.",{exact:true}).waitFor();
    assert.equal(await altered.locator(".aux-case").count(),0);
    assert.equal(await altered.getByText("0 canonical verification records for this claim",{exact:true}).count(),1);
    await altered.close();
  } finally {
    await browser.close();
  }
})().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
