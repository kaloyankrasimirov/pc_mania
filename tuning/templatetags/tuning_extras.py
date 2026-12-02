from django import template

register = template.Library()


@register.simple_tag
def tuning_summary(cpu_boost_mhz, gpu_core_mhz=None, gpu_mem_mhz=None):
    parts = [f"CPU +{cpu_boost_mhz} MHz"]

    if gpu_core_mhz is not None:
        parts.append(f"GPU Core +{gpu_core_mhz} MHz")
    if gpu_mem_mhz is not None:
        parts.append(f"GPU Mem +{gpu_mem_mhz} MHz")

    return " · ".join(parts)