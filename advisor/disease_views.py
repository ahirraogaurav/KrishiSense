from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from . import disease
from .disease_info import describe, parse
from .models import DiseaseScan

MAX_BYTES = 5 * 1024 * 1024

def _result_ctx(scan):
    top = [dict(describe(c), pct=round(p * 100)) for c, p in scan.top3]
    return dict(scan=scan, best=top[0], top=top, original=scan.original, overlay=scan.overlay,
                unsure=top[0]["pct"] < 60)

def _render(request, ctx):
    ctx["crops"] = sorted({parse(c)[0] for c in disease.class_names()})
    return render(request, "advisor/disease.html", ctx)

@login_required
def disease_check(request):
    if request.method == "POST":
        f = request.FILES.get("leaf")
        if not f:
            messages.error(request, "Choose a leaf photo first.")
        elif f.size > MAX_BYTES:
            messages.error(request, "That photo is larger than 5 MB. Please upload a smaller one.")
        else:
            try:
                img = disease.open_image(f)
            except Exception:
                messages.error(request, "That file could not be read as an image. Try a JPG or PNG photo.")
            else:
                try:
                    preds, original, overlay = disease.analyse(img)
                except disease.DiseaseModelUnavailable as e:
                    messages.error(request, f"Disease detection is not set up on this server. {e}")
                else:
                    scan = DiseaseScan.objects.create(
                        user=request.user, label=preds[0][0], confidence=preds[0][1],
                        top3=[[c, round(p, 4)] for c, p in preds], original=original, overlay=overlay)
                    messages.success(request, "Result saved to your history.")
                    return redirect("disease_result", pk=scan.pk)   # redirect so a refresh does not re-upload
    return _render(request, {})

@login_required
def disease_result(request, pk):
    scan = get_object_or_404(DiseaseScan, pk=pk, user=request.user)
    return _render(request, _result_ctx(scan))