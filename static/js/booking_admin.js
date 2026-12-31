function showBookingNotice(message, level, linkUrl) {
    let notice = document.getElementById("booking-action-notice");
    if (!notice) {
        notice = document.createElement("div");
        notice.id = "booking-action-notice";
        notice.setAttribute("role", "status");
        notice.setAttribute("aria-live", "polite");
        const content = document.getElementById("content-main") || document.body;
        content.prepend(notice);
    }

    notice.className = `booking-action-notice booking-action-notice-${level}`;
    notice.replaceChildren(document.createTextNode(message));

    if (linkUrl) {
        const link = document.createElement("a");
        link.href = linkUrl;
        link.target = "_blank";
        link.rel = "noopener noreferrer";
        link.textContent = " Open WhatsApp";
        notice.appendChild(link);
    }
}

function updateBookingRow(row, status, actions, csrfToken) {
    const statusCell = row.querySelector(".field-status");
    const actionCell = row.querySelector(".field-booking_actions");
    if (!statusCell || !actionCell) {
        return;
    }

    const bookingId =
        row.dataset.bookingId ||
        actionCell.querySelector(".booking-action-button")?.dataset.bookingId;
    row.dataset.bookingId = bookingId;
    statusCell.textContent = status;
    let actionContainer = actionCell.querySelector(".booking-admin-actions");
    if (!actionContainer) {
        actionContainer = document.createElement("div");
        actionContainer.className = "booking-admin-actions";
        actionCell.replaceChildren(actionContainer);
    }
    actionContainer.replaceChildren();

    if (!actions.length) {
        actionCell.textContent = "—";
        return;
    }

    for (const action of actions) {
        const button = document.createElement("button");
        button.type = "button";
        button.className = `booking-action-button booking-action-${action.action}`;
        button.dataset.actionUrl = action.url;
        button.dataset.target = ["confirm", "reject"].includes(action.action) ? "_blank" : "_self";
        button.dataset.csrfToken = csrfToken;
        button.dataset.bookingId = bookingId;
        button.dataset.action = action.action;
        if (action.action === "delete") {
            button.dataset.confirmMessage = `Permanently delete booking #${row.dataset.bookingId}?`;
        }
        button.textContent = action.label;
        actionContainer.appendChild(button);
    }
}

async function submitBookingAction(button) {
    const action = button.dataset.action;
    let whatsappWindow = null;
    if (["confirm", "reject"].includes(action)) {
        whatsappWindow = window.open("about:blank", "_blank");
    }

    button.disabled = true;
    button.setAttribute("aria-busy", "true");

    try {
        const response = await fetch(button.dataset.actionUrl, {
            method: "POST",
            credentials: "same-origin",
            headers: {
                Accept: "application/json",
                "X-CSRFToken": button.dataset.csrfToken,
            },
            cache: "no-store",
        });
        const result = await response.json();
        if (!response.ok || !result.success) {
            throw new Error(result.message || "The booking action could not be completed.");
        }

        const row = button.closest("tr");
        if (action === "delete") {
            if (row) {
                row.remove();
            }
        } else if (row) {
            updateBookingRow(row, result.status, result.actions, button.dataset.csrfToken);
        }

        if (whatsappWindow && result.whatsapp_url) {
            whatsappWindow.location.href = result.whatsapp_url;
        } else if (whatsappWindow) {
            whatsappWindow.close();
        }

        showBookingNotice(
            result.message,
            result.whatsapp_url || !["confirm", "reject"].includes(action) ? "success" : "warning",
            !whatsappWindow && result.whatsapp_url ? result.whatsapp_url : ""
        );
    } catch (error) {
        if (whatsappWindow) {
            whatsappWindow.close();
        }
        button.disabled = false;
        button.removeAttribute("aria-busy");
        showBookingNotice(
            error instanceof Error ? error.message : "The booking action could not be completed.",
            "error"
        );
    }
}

async function refreshBookingStatuses() {
    const buttons = Array.from(document.querySelectorAll(".booking-action-button[data-booking-id]"));
    if (!buttons.length) {
        return;
    }

    const rowsById = new Map(
        buttons.map((button) => [button.dataset.bookingId, button.closest("tr")])
    );
    const url = new URL("statuses/", window.location.href);
    url.searchParams.set("ids", Array.from(rowsById.keys()).join(","));

    try {
        const response = await fetch(url, {
            credentials: "same-origin",
            headers: { Accept: "application/json" },
            cache: "no-store",
        });
        const result = await response.json();
        if (!response.ok || !result.success) {
            throw new Error(result.message || "Booking statuses could not be refreshed.");
        }

        const returnedIds = new Set(result.bookings.map((booking) => String(booking.id)));
        for (const [bookingId, row] of rowsById) {
            if (!returnedIds.has(bookingId)) {
                row?.remove();
            }
        }

        for (const booking of result.bookings) {
            const row = rowsById.get(String(booking.id));
            const csrfToken = row?.querySelector(".booking-action-button")?.dataset.csrfToken;
            if (row && csrfToken) {
                updateBookingRow(row, booking.status, booking.actions, csrfToken);
            }
        }
    } catch (error) {
        showBookingNotice(
            error instanceof Error ? error.message : "Booking statuses could not be refreshed.",
            "error"
        );
    }
}

document.addEventListener("click", (event) => {
    if (!(event.target instanceof Element)) {
        return;
    }

    const button = event.target.closest(".booking-action-button");
    if (!button || button.disabled) {
        return;
    }

    if (button.dataset.confirmMessage && !window.confirm(button.dataset.confirmMessage)) {
        return;
    }

    submitBookingAction(button);
});

window.addEventListener("pageshow", refreshBookingStatuses);
