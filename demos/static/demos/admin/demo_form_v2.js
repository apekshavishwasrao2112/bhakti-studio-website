(function () {
    function initializeDemoCategoryField() {
        const languageSelect = document.getElementById("id_language");
        const categorySelect = document.getElementById("id_category");
        if (!languageSelect || !categorySelect) return;

        const categories = {
            hindi: [["general", "Hindi Demos"]],
            marathi: [
                ["election", "Election"],
                ["campaign", "Campaign"],
                ["loudspeaker", "Loudspeaker"],
                ["production", "Production"],
                ["events", "Events"],
            ],
        };
        const legacyCategory = categorySelect.dataset.legacyCategory;
        const initialLanguage = languageSelect.value;
        const initialCategory = categorySelect.value;

        function updateCategories(language, selectedCategory, keepLegacy) {
            const options = categories[language] || [];
            categorySelect.replaceChildren(new Option("Select category", ""));

            options.forEach(function (category) {
                categorySelect.add(new Option(category[1], category[0]));
            });

            if (keepLegacy && legacyCategory && language === initialLanguage) {
                categorySelect.add(new Option("Existing category: " + legacyCategory, legacyCategory));
            }

            categorySelect.size = language === "marathi" && !selectedCategory ? 5 : 1;
            if (language === "hindi") {
                categorySelect.value = "general";
            } else if (selectedCategory && Array.from(categorySelect.options).some(function (option) {
                return option.value === selectedCategory;
            })) {
                categorySelect.value = selectedCategory;
            }
        }

        updateCategories(initialLanguage, initialCategory, true);
        languageSelect.addEventListener("change", function () {
            updateCategories(languageSelect.value, "", false);
        });
        categorySelect.addEventListener("change", function () {
            categorySelect.size = 1;
        });
    }

    if (document.readyState === "loading") {
        document.addEventListener("DOMContentLoaded", initializeDemoCategoryField, {once: true});
    } else {
        initializeDemoCategoryField();
    }
})();
