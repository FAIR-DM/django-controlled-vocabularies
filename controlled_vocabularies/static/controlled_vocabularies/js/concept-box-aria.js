// Tom Select hides the select it replaces and copies only `aria-label` to the control a person uses,
// so a box's `aria-invalid` and `aria-describedby` are copied onto that control here (FS-009 US-15).
(function () {
    "use strict";

    var ATTRIBUTES = ["aria-invalid", "aria-describedby"];

    function copyAttributes(select) {
        var control = select.tomselect ? select.tomselect.control_input : null;
        if (!control) {
            return;
        }
        ATTRIBUTES.forEach(function (name) {
            if (select.hasAttribute(name)) {
                control.setAttribute(name, select.getAttribute(name));
            }
        });
    }

    function copyAll() {
        document
            .querySelectorAll("[data-concepts-by-vocabulary] select[data-tomselect]")
            .forEach(copyAttributes);
    }

    // django-tomselect starts each control on DOMContentLoaded, so the copy waits a tick after it.
    if (document.readyState === "loading") {
        document.addEventListener("DOMContentLoaded", function () {
            setTimeout(copyAll, 0);
        });
    } else {
        copyAll();
    }
})();
