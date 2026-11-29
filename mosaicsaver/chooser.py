# Mosaic Saver — Copyright (c) 2026 Denis Grenier & Claude AI (Anthropic)
# Licence PolyForm Noncommercial 1.0.0 — voir le fichier LICENSE.
"""Choix de la case cible (et donc de l'image suivante).

Problème : en zoomant « vers l'avant », l'image suivante doit avoir la couleur de
la case visée. Si l'on choisit simplement la case la mieux assortie, on est attiré
vers les couleurs les plus fréquentes et les images les plus uniformes (ciel blanc,
murs…), et l'enchaînement finit par tourner en rond dans des images ternes.

Remèdes appliqués ici :
- les images trop peu contrastées ne sont jamais choisies comme image suivante ;
- saut de couleur minimal entre l'image actuelle et la suivante (ΔE) ;
- éloignement des couleurs des dernières cibles (pas de retour en arrière) ;
- préférence pour les images contrastées (écart-type de luminance) ;
- si l'enchaînement s'enlise malgré tout, saut vers une image contrastée tirée au
  hasard (la correction colorimétrique assure la continuité visuelle).
Chaque contrainte est relâchée progressivement si aucune case ne la satisfait."""
import numpy as np

NORMAL, ESCAPE = "normal", "escape"


def _known(detail, idxs, get_detail, budget):
    """Contraste des images `idxs`, en calculant au plus `budget` valeurs inconnues."""
    out = detail[idxs].astype(np.float64)
    if get_detail is not None:
        for j in np.flatnonzero(~np.isfinite(out)):
            if budget <= 0:
                break
            out[j] = get_detail(int(idxs[j]))
            budget -= 1
    return out


def is_stuck(cur_detail, recent_target_labs, min_contrast, spread=12.0, n=3):
    """Enlisement : image actuelle trop uniforme, ou dernières cibles toutes de la même teinte."""
    if np.isfinite(cur_detail) and cur_detail < min_contrast:
        return True
    if len(recent_target_labs) >= n:
        labs = np.asarray(recent_target_labs[-n:])
        d = np.linalg.norm(labs[:, None, :] - labs[None, :, :], axis=2)
        return bool(d.max() < spread)
    return False


def choose_escape(matcher, cell_lab, recent_ids, detail, rng, min_contrast,
                  get_detail=None, tries=60):
    """Image contrastée tirée au hasard ; case visée = celle dont la couleur s'en rapproche le plus."""
    pool = np.array([i for i in rng.permutation(matcher.n)[:tries * 4] if int(i) not in recent_ids],
                    dtype=int)
    if not len(pool):
        pool = rng.permutation(matcher.n)[:tries]
    pool = pool[:tries]
    det = _known(detail, pool, get_detail, budget=tries)
    finite = np.isfinite(det)
    floor = max(min_contrast, float(np.nanmedian(det)) if finite.any() else 0.0)
    good = pool[finite & (det >= floor)]
    tile = int(rng.choice(good if len(good) else pool))
    dist = np.linalg.norm(cell_lab - matcher.lab[tile], axis=1)
    cell = int(rng.choice(np.argsort(dist)[:5]))
    return cell, tile, float(dist[cell])


def choose_target(matcher, cell_lab, cur_idx, recent_ids, recent_target_labs, detail,
                  rng, k_req, min_jump=20.0, prefer_detail=0.5, min_contrast=10.0,
                  escape=True, get_detail=None, max_dist=30.0,
                  sample_n=400, top=8, per_cell=8, detail_budget=80):
    """-> (case, image, distance ΔE entre l'image et la case, mode NORMAL/ESCAPE).

    cell_lab          : (N*N, 3) couleurs Lab des cases de l'image actuelle
    cur_idx           : index de l'image actuelle
    recent_ids        : images à ne pas choisir (déjà vues / affichées ailleurs)
    recent_target_labs: couleurs Lab des dernières images cibles (les plus récentes à la fin)
    detail            : (n_images,) contraste de chaque image (NaN si inconnu, complété à la
                        volée par get_detail(i), au plus detail_budget calculs par appel)
    min_contrast      : contraste en dessous duquel une image n'est jamais choisie
    escape            : autorise le saut vers une image aléatoire en cas d'enlisement
    max_dist          : écart de couleur (ΔE) accepté entre la case et l'image cible ; la
                        correction colorimétrique masque l'écart pendant la transition.
    """
    detail = np.asarray(detail)
    escape_args = (matcher, cell_lab, recent_ids, detail, rng, min_contrast, get_detail)
    cur_det = _known(detail, np.array([cur_idx]), get_detail, 1)[0]
    if escape and is_stuck(cur_det, recent_target_labs, min_contrast):
        return (*choose_escape(*escape_args), ESCAPE)

    n_cells = len(cell_lab)
    sample = rng.choice(n_cells, size=min(n_cells, sample_n), replace=False)
    kk = min(matcher.n, max(k_req, 40) + len(recent_ids) + 1)
    sd, si = matcher.query(cell_lab[sample], kk)

    # plusieurs images candidates par case : la plus proche, plus celles à moins de max_dist
    cells, tiles, dists = [], [], []
    for row, cell in enumerate(sample):
        taken = 0
        for d, i in zip(sd[row], si[row]):
            if int(i) in recent_ids:
                continue
            if taken and d > max_dist:
                break
            cells.append(int(cell)); tiles.append(int(i)); dists.append(float(d))
            taken += 1
            if taken >= per_cell:
                break
    if not cells:
        return int(sample[0]), int(si[0, 0]), float(sd[0, 0]), NORMAL
    cells, tiles, dists = np.array(cells), np.array(tiles), np.array(dists)

    # contraste des candidates (les inconnues sont calculées, les mieux assorties d'abord)
    order = np.argsort(dists)
    uniq = list(dict.fromkeys(tiles[order].tolist()))
    known = _known(detail, np.array(uniq), get_detail, detail_budget)
    lookup = dict(zip(uniq, known.tolist()))
    tdet_abs = np.array([lookup[t] for t in tiles.tolist()])
    finite = np.isfinite(tdet_abs)
    ref = float(np.nanmedian(tdet_abs)) if finite.any() else 1.0
    tdet = np.where(finite, tdet_abs, ref) / max(ref, 1e-6)   # 1 = contraste médian

    tile_lab = matcher.lab[tiles]
    jump = np.linalg.norm(tile_lab - matcher.lab[cur_idx], axis=1)
    if len(recent_target_labs):
        past = np.asarray(recent_target_labs)[None, :, :]
        novelty = np.linalg.norm(tile_lab[:, None, :] - past, axis=2).min(axis=1)
    else:
        novelty = np.full(len(tiles), np.inf)

    # images trop uniformes : exclues (seuil absolu ; inconnues = non retenues tant
    # qu'il existe des candidates mesurées), puis préférence relative au contraste
    lively = finite & (tdet_abs >= min_contrast) & (tdet >= 0.6 * prefer_detail)
    if not lively.any():
        if escape:
            return (*choose_escape(*escape_args), ESCAPE)
        lively[:] = True

    # contraintes de diversité, relâchées si nécessaire
    for factor in (1.0, 0.5, 0.25, 0.0):
        thr = min_jump * factor
        ok = (jump >= thr) & (novelty >= 0.75 * thr) & lively
        if ok.any():
            break
    if factor == 0.0 and escape and min_jump > 0:
        # plus aucune case ne permet de changer de couleur : on s'enlise
        return (*choose_escape(*escape_args), ESCAPE)
    idx = np.flatnonzero(ok)

    # score (plus bas = meilleur) : bonne correspondance, image contrastée, couleur nouvelle
    score = (dists[idx]
             - prefer_detail * 12.0 * np.clip(tdet[idx], 0, 2.5)
             - 0.15 * np.minimum(jump[idx], 60)
             - 0.10 * np.minimum(novelty[idx], 60))
    best = idx[np.argsort(score)[:top]]
    pick = int(rng.choice(best))
    return int(cells[pick]), int(tiles[pick]), float(dists[pick]), NORMAL
