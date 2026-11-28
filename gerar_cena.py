"""Teste: Nano Banana (Gemini) gera cena de uso a partir da foto REAL do produto.
Uso: python gerar_cena.py <modelo> <saida.png>   (chave em GEMINI_API_KEY)"""
import base64, json, os, sys, urllib.request, urllib.error

PROMPT = ("Use this exact product photo as reference. Keep the product IDENTICAL "
          "(same shape, colors, details, proportions). Change only the scene: place it on a "
          "realistic kitchen countertop set for breakfast, warm soft morning light, cozy, "
          "photographic, vertical 4:5. No text, no letters, no logos added.")

def main(modelo, saida):
    oferta = json.load(open("ofertas/2026-11-28.json"))
    oferta = oferta[0] if isinstance(oferta, list) else oferta["ofertas"][0]
    foto = urllib.request.urlopen(oferta["foto"]).read()
    corpo = {"contents": [{"parts": [
        {"text": PROMPT},
        {"inline_data": {"mime_type": "image/jpeg", "data": base64.b64encode(foto).decode()}}]}],
        "generationConfig": {"responseModalities": ["IMAGE"], "imageConfig": {"aspectRatio": "4:5"}}}
    req = urllib.request.Request(
        f"https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent",
        json.dumps(corpo).encode(),
        {"Content-Type": "application/json", "x-goog-api-key": os.environ["GEMINI_API_KEY"]})
    try:
        r = json.load(urllib.request.urlopen(req, timeout=180))
    except urllib.error.HTTPError as e:
        print("ERRO", e.code, e.read().decode()[:600]); return
    for p in r["candidates"][0]["content"]["parts"]:
        d = p.get("inlineData") or p.get("inline_data")
        if d:
            open(saida, "wb").write(base64.b64decode(d["data"])); print("OK", saida); return
    print("SEM IMAGEM", json.dumps(r)[:500])

if __name__ == "__main__":
    main(*sys.argv[1:3])
