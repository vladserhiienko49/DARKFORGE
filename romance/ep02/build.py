# assembles scene.html: helpers + head() reused from episode 1 (read only) + body.js
s=open('../ep01v5/scene.html').read()
helpers=s[:s.index('function head(p){')]
head=s[s.index('function head(p){'):s.index('function body(p){')]
head=head.replace("const sway=Math.sin(t*1.3)*9;","const sway=p.sway;")
open('scene.html','w').write(helpers+head+open('body.js').read()+"</script>\n")
