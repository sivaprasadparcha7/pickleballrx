# "For brands" page: how a paddle brand gets a paddle tested, and what it can and can't expect.
_n_xray, _n_grit = len(XRAY), len(LABS["grit"])
write("for-brands.html", page("Get Your Paddle Tested: For Paddle Brands | Pickleball Rx", f'''
<section class="hero" style="padding:48px 0"><div class="wrap" style="grid-template-columns:1fr"><div>
  <span class="tag">For brands</span>
  <h1>Show players what's <em>inside</em> your paddle.</h1>
  <p>Send us a paddle. We X-ray it, put its grit under a microscope, measure it and play it. Then we show players what we found.</p>
  <div class="btn-row"><a class="btn yellow" href="{INSTAGRAM}" rel="noopener">Message us on Instagram</a><a class="btn ghost" href="#get">See what you get</a></div>
</div></div></section>
<div class="wrap">
<section id="get">
  <h2>What we can do with your paddle</h2>
  <div class="tools">
    <a class="tool" href="lab.html"><div class="ico">X</div><h3>X-ray</h3><p>A labeled look at the core, edge ring and handle, on its own page. We've done {_n_xray} so far.</p><span class="go">See X-rays &rarr;</span></a>
    <a class="tool" href="grit.html"><div class="ico">&micro;</div><h3>Grit under a microscope</h3><p>Your surface in 4K, next to {_n_grit} others we've photographed.</p><span class="go">See the Grit Lab &rarr;</span></a>
    <a class="tool" href="spin.html"><div class="ico">RPM</div><h3>Spin and durability</h3><p>Filmed at 960 frames per second, new and again after real play.</p><span class="go">See spin results &rarr;</span></a>
    <a class="tool" href="arm-score.html"><div class="ico">ARM</div><h3>Arm &amp; Elbow Score</h3><p>Shock and vibration measured at the handle, wrist and elbow. Built by a physician.</p><span class="go">See the scores &rarr;</span></a>
    <a class="tool" href="specs.html"><div class="ico">SW</div><h3>Measured specs</h3><p>Swing weight, twist weight and static weight on a shareable card.</p><span class="go">See spec cards &rarr;</span></a>
    <a class="tool" href="videos.html"><div class="ico">&#9654;</div><h3>Video</h3><p>Unboxings, play tests, comparisons and founder interviews on YouTube and Instagram.</p><span class="go">Watch &rarr;</span></a>
  </div>
</section>
<section style="padding-top:0">
  <h2>Who you'll reach</h2>
  <div class="gbx-facts">
    <div><b>12,500</b><span>YouTube subscribers</span></div>
    <div><b>107,000</b><span>YouTube and Instagram views, Nov 29 to Dec 28, 2026</span></div>
    <div><b>{_n_xray}</b><span>paddles X-rayed</span></div>
  </div>
</section>
<section style="padding-top:0">
  <h2>How it works</h2>
  <ol>
    <li><strong>Message us</strong> with the paddle's name, its release date and anything that must stay private until then.</li>
    <li><strong>Send the paddle.</strong> Two are better than one, so we can check whether they match.</li>
    <li><strong>We test it</strong> and publish what we find, on the site and on video.</li>
  </ol>
</section>
<section style="padding-top:0">
  <h2>Our rules</h2>
  <ul>
    <li>You can't buy a result, a score or a place on our Leader Board.</li>
    <li>You don't see or approve results before they go up. If you think a number is wrong, tell us and we'll check it.</li>
    <li>We say when a brand sent us the paddle, paid us or gives us a commission.</li>
    <li>We keep unreleased paddles private until the date we agree on.</li>
  </ul>
  <p><a class="btn" href="{INSTAGRAM}" rel="noopener">Message @picklebrx</a></p>
</section>
</div>''', 0, "", desc="Paddle brands: get your paddle X-rayed, scanned under a microscope, spin tested and shown to players by Pickleball Rx.", crumbs=[("For brands", None)]))
