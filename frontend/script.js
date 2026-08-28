/* ============================================================
   AI FACULTY ALLOCATOR
   LOGIN + BACKGROUND CAROUSEL + ALLOCATION
   ============================================================ */


/* ============================================================
   GLOBAL STATE
   ============================================================ */

let currentFacultyId = null;
let facultyToken = null;

let currentSlide = 0;
let carouselTimer = null;


/* ============================================================
   DOM READY
   ============================================================ */

document.addEventListener("DOMContentLoaded", () => {

    initializeLogin();

    initializeCarousel();

    initializePasswordToggle();

    initializeLogout();

    checkExistingLogin();

    initializeAllocator();

});


/* ============================================================
   LOGIN
   ============================================================ */

function initializeLogin() {

    const loginForm =
        document.getElementById("loginForm");

    if (!loginForm) {
        return;
    }

    loginForm.addEventListener(
        "submit",
        async (event) => {

            event.preventDefault();

            const facultyIdInput =
                document.getElementById("facultyId");

            const passwordInput =
                document.getElementById("password");

            const loginButton =
                document.getElementById("loginButton");

            const loginError =
                document.getElementById("loginError");

            const facultyId =
                facultyIdInput.value
                    .trim()
                    .toUpperCase();

            const password =
                passwordInput.value;

            loginError.textContent = "";

            if (!facultyId || !password) {

                loginError.textContent =
                    "Please enter Faculty ID and Password.";

                return;
            }

            loginButton.disabled = true;

            loginButton.innerHTML =
                '<i class="fa-solid fa-spinner fa-spin"></i> Logging in...';

            try {

                const formData =
                    new FormData();

                formData.append(
                    "faculty_id",
                    facultyId
                );

                formData.append(
                    "password",
                    password
                );

                const response =
                    await fetch(
                        "/api/login",
                        {
                            method: "POST",
                            body: formData
                        }
                    );

                let data = {};

                try {

                    data =
                        await response.json();

                } catch {

                    data = {};

                }

                if (!response.ok) {

                    throw new Error(
                        data.detail ||
                        data.message ||
                        "Invalid Faculty ID or Password."
                    );

                }

                if (!data.token) {

                    throw new Error(
                        "Login response did not contain a token."
                    );

                }

                facultyToken =
                    data.token;

                currentFacultyId =
                    data.faculty_id ||
                    facultyId;

                localStorage.setItem(
                    "facultyToken",
                    facultyToken
                );

                localStorage.setItem(
                    "facultyId",
                    currentFacultyId
                );

                showApplication(
                    currentFacultyId
                );

            } catch (error) {

                console.error(
                    "Login error:",
                    error
                );

                loginError.textContent =
                    error.message ||
                    "Unable to login. Please try again.";

            } finally {

                loginButton.disabled = false;

                loginButton.innerHTML =
                    '<span>LOGIN</span>' +
                    '<i class="fa-solid fa-arrow-right"></i>';

            }

        }
    );

}


/* ============================================================
   CHECK EXISTING LOGIN
   ============================================================ */

function checkExistingLogin() {

    const savedToken =
        localStorage.getItem(
            "facultyToken"
        );

    const savedFacultyId =
        localStorage.getItem(
            "facultyId"
        );

    if (
        savedToken &&
        savedFacultyId
    ) {

        facultyToken =
            savedToken;

        currentFacultyId =
            savedFacultyId;

        showApplication(
            savedFacultyId
        );

    } else {

        showLogin();

    }

}


/* ============================================================
   SHOW LOGIN
   ============================================================ */

function showLogin() {

    const loginPage =
        document.getElementById(
            "loginPage"
        );

    const appPage =
        document.getElementById(
            "appPage"
        );

    if (loginPage) {

        loginPage.classList.remove(
            "hidden"
        );

    }

    if (appPage) {

        appPage.classList.add(
            "hidden"
        );

    }

}


/* ============================================================
   SHOW APPLICATION
   ============================================================ */

function showApplication(
    facultyId
) {

    const loginPage =
        document.getElementById(
            "loginPage"
        );

    const appPage =
        document.getElementById(
            "appPage"
        );

    const loggedFaculty =
        document.getElementById(
            "loggedFaculty"
        );

    if (loginPage) {

        loginPage.classList.add(
            "hidden"
        );

    }

    if (appPage) {

        appPage.classList.remove(
            "hidden"
        );

    }

    if (loggedFaculty) {

        loggedFaculty.textContent =
            "Faculty ID: " +
            facultyId;

    }

}


/* ============================================================
   LOGOUT
   ============================================================ */

function initializeLogout() {

    const logoutButton =
        document.getElementById(
            "logoutButton"
        );

    if (!logoutButton) {
        return;
    }

    logoutButton.addEventListener(
        "click",
        () => {

            localStorage.removeItem(
                "facultyToken"
            );

            localStorage.removeItem(
                "facultyId"
            );

            facultyToken = null;

            currentFacultyId = null;

            const loginForm =
                document.getElementById(
                    "loginForm"
                );

            const loginError =
                document.getElementById(
                    "loginError"
                );

            if (loginForm) {
                loginForm.reset();
            }

            if (loginError) {
                loginError.textContent = "";
            }

            showLogin();

        }
    );

}


/* ============================================================
   PASSWORD SHOW / HIDE
   ============================================================ */

function initializePasswordToggle() {

    const toggleButton =
        document.getElementById(
            "passwordToggle"
        );

    const passwordInput =
        document.getElementById(
            "password"
        );

    if (
        !toggleButton ||
        !passwordInput
    ) {
        return;
    }

    toggleButton.addEventListener(
        "click",
        () => {

            const icon =
                toggleButton.querySelector(
                    "i"
                );

            if (
                passwordInput.type ===
                "password"
            ) {

                passwordInput.type =
                    "text";

                if (icon) {

                    icon.classList.remove(
                        "fa-eye"
                    );

                    icon.classList.add(
                        "fa-eye-slash"
                    );

                }

            } else {

                passwordInput.type =
                    "password";

                if (icon) {

                    icon.classList.remove(
                        "fa-eye-slash"
                    );

                    icon.classList.add(
                        "fa-eye"
                    );

                }

            }

        }
    );

}


/* ============================================================
   BACKGROUND IMAGE CAROUSEL
   ============================================================ */

function initializeCarousel() {

    const slides =
        document.querySelectorAll(
            ".background-slide"
        );

    const dots =
        document.querySelectorAll(
            ".carousel-dot"
        );

    const nextButton =
        document.getElementById(
            "carouselNext"
        );

    const previousButton =
        document.getElementById(
            "carouselPrev"
        );

    if (!slides.length) {
        return;
    }

    function showSlide(index) {

        if (index >= slides.length) {
            index = 0;
        }

        if (index < 0) {
            index =
                slides.length - 1;
        }

        slides.forEach(
            (slide, i) => {

                slide.classList.toggle(
                    "active",
                    i === index
                );

            }
        );

        dots.forEach(
            (dot, i) => {

                dot.classList.toggle(
                    "active",
                    i === index
                );

            }
        );

        currentSlide =
            index;

    }

    function nextSlide() {

        showSlide(
            currentSlide + 1
        );

    }

    function previousSlide() {

        showSlide(
            currentSlide - 1
        );

    }

    function stopCarousel() {

        if (carouselTimer) {

            clearInterval(
                carouselTimer
            );

            carouselTimer = null;
        }

    }

    function startCarousel() {

        stopCarousel();

        carouselTimer =
            setInterval(
                nextSlide,
                5000
            );

    }

    function restartCarousel() {

        startCarousel();

    }

    if (nextButton) {

        nextButton.addEventListener(
            "click",
            () => {

                nextSlide();

                restartCarousel();

            }
        );

    }

    if (previousButton) {

        previousButton.addEventListener(
            "click",
            () => {

                previousSlide();

                restartCarousel();

            }
        );

    }

    dots.forEach(
        (dot, index) => {

            dot.addEventListener(
                "click",
                () => {

                    showSlide(
                        index
                    );

                    restartCarousel();

                }
            );

        }
    );

    const loginPage =
        document.getElementById(
            "loginPage"
        );

    if (loginPage) {

        loginPage.addEventListener(
            "mouseenter",
            stopCarousel
        );

        loginPage.addEventListener(
            "mouseleave",
            startCarousel
        );

    }

    showSlide(0);

    startCarousel();

}


/* ============================================================
   ALLOCATOR INITIALIZATION
   ============================================================ */

function initializeAllocator() {

    const allocationForm =
        document.getElementById(
            "allocationForm"
        );

    if (!allocationForm) {
        return;
    }

    initializeParameterCalculations();

    initializeWeightSliders();

    initializeFileInputs();

    initializeTabs();

    initializeSampleDownload();

    initializeValidation();

    initializeAllocation();

}


/* ============================================================
   PARAMETER CALCULATIONS
   ============================================================ */

function initializeParameterCalculations() {

    const numSections =
        document.getElementById(
            "numSections"
        );

    const sectionsPerFaculty =
        document.getElementById(
            "sectionsPerFaculty"
        );

    if (
        !numSections ||
        !sectionsPerFaculty
    ) {
        return;
    }

    function calculate() {

        const sections =
            parseInt(
                numSections.value
            ) || 0;

        const perFaculty =
            parseInt(
                sectionsPerFaculty.value
            ) || 0;

        const resultElement =
            document.getElementById(
                "calcFacultyRequired"
            );

        const formulaElement =
            document.getElementById(
                "calcFormula"
            );

        const divisibilityBadge =
            document.getElementById(
                "divisibilityBadge"
            );

        if (
            sections > 0 &&
            perFaculty > 0
        ) {

            const facultyRequired =
                Math.ceil(
                    sections /
                    perFaculty
                );

            if (resultElement) {

                resultElement.textContent =
                    facultyRequired +
                    " faculty per subject";

            }

            if (formulaElement) {

                formulaElement.textContent =
                    "Formula: " +
                    sections +
                    " sections / " +
                    perFaculty +
                    " sections per faculty";

            }

            if (divisibilityBadge) {

                const valid =
                    sections %
                    perFaculty ===
                    0;

                divisibilityBadge.classList.toggle(
                    "valid",
                    valid
                );

                divisibilityBadge.classList.toggle(
                    "invalid",
                    !valid
                );

                divisibilityBadge.innerHTML =
                    valid
                        ?
                        '<i class="fa-solid fa-check-circle"></i> Valid Division'
                        :
                        '<i class="fa-solid fa-triangle-exclamation"></i> Uneven Division';

            }

        }

    }

    numSections.addEventListener(
        "input",
        calculate
    );

    sectionsPerFaculty.addEventListener(
        "input",
        calculate
    );

    calculate();

}


/* ============================================================
   WEIGHT SLIDERS
   ============================================================ */

function initializeWeightSliders() {

    const sliders = [

        {
            input: "weightPref",
            output: "valPref"
        },

        {
            input: "weightExp",
            output: "valExp"
        },

        {
            input: "weightSkill",
            output: "valSkill"
        },

        {
            input: "weightQual",
            output: "valQual"
        }

    ];

    sliders.forEach(
        item => {

            const input =
                document.getElementById(
                    item.input
                );

            const output =
                document.getElementById(
                    item.output
                );

            if (
                !input ||
                !output
            ) {
                return;
            }

            input.addEventListener(
                "input",
                () => {

                    output.textContent =
                        input.value +
                        "%";

                    updateWeightTotal();

                }
            );

        }
    );

    updateWeightTotal();

}


/* ============================================================
   WEIGHT TOTAL
   ============================================================ */

function updateWeightTotal() {

    const ids = [

        "weightPref",
        "weightExp",
        "weightSkill",
        "weightQual"

    ];

    let total = 0;

    ids.forEach(
        id => {

            const element =
                document.getElementById(
                    id
                );

            if (element) {

                total +=
                    Number(
                        element.value
                    ) || 0;

            }

        }
    );

    const totalElement =
        document.getElementById(
            "weightsTotal"
        );

    if (totalElement) {

        totalElement.textContent =
            "Total: " +
            total +
            "%";

        totalElement.classList.toggle(
            "valid",
            total === 100
        );

        totalElement.classList.toggle(
            "invalid",
            total !== 100
        );

    }

}


/* ============================================================
   FILE INPUTS
   ============================================================ */

function initializeFileInputs() {

    const files = [

        {
            input: "filePref",
            name: "namePref",
            dropzone: "dropzonePref"
        },

        {
            input: "fileExp",
            name: "nameExp",
            dropzone: "dropzoneExp"
        },

        {
            input: "fileCourse",
            name: "nameCourse",
            dropzone: "dropzoneCourse"
        }

    ];

    files.forEach(
        item => {

            const input =
                document.getElementById(
                    item.input
                );

            const name =
                document.getElementById(
                    item.name
                );

            const dropzone =
                document.getElementById(
                    item.dropzone
                );

            if (!input) {
                return;
            }

            if (dropzone) {

                dropzone.addEventListener(
                    "click",
                    event => {

                        if (
                            event.target.tagName !==
                            "A"
                        ) {

                            input.click();

                        }

                    }
                );

            }

            input.addEventListener(
                "change",
                () => {

                    if (
                        input.files &&
                        input.files.length
                    ) {

                        if (name) {

                            name.textContent =
                                input.files[0].name;

                        }

                        if (dropzone) {

                            dropzone.classList.add(
                                "has-file"
                            );

                        }

                    }

                }
            );

            if (dropzone) {

                dropzone.addEventListener(
                    "dragover",
                    event => {

                        event.preventDefault();

                        dropzone.classList.add(
                            "dragover"
                        );

                    }
                );

                dropzone.addEventListener(
                    "dragleave",
                    () => {

                        dropzone.classList.remove(
                            "dragover"
                        );

                    }
                );

                dropzone.addEventListener(
                    "drop",
                    event => {

                        event.preventDefault();

                        dropzone.classList.remove(
                            "dragover"
                        );

                        const droppedFiles =
                            event.dataTransfer.files;

                        if (
                            droppedFiles.length
                        ) {

                            input.files =
                                droppedFiles;

                            input.dispatchEvent(
                                new Event(
                                    "change"
                                )
                            );

                        }

                    }
                );

            }

        }
    );

}


/* ============================================================
   SAMPLE DOWNLOAD
   ============================================================ */

function initializeSampleDownload() {

    const button =
        document.getElementById(
            "btnDownloadSample"
        );

    if (!button) {
        return;
    }

    button.addEventListener(
        "click",
        async () => {

            try {

                const response =
                    await fetch(
                        "/api/sample-data",
                        {
                            method: "POST"
                        }
                    );

                if (!response.ok) {

                    throw new Error(
                        "Unable to download sample files."
                    );

                }

                const blob =
                    await response.blob();

                const url =
                    window.URL.createObjectURL(
                        blob
                    );

                const link =
                    document.createElement(
                        "a"
                    );

                link.href =
                    url;

                link.download =
                    "faculty_sample_excel_files.zip";

                document.body.appendChild(
                    link
                );

                link.click();

                link.remove();

                window.URL.revokeObjectURL(
                    url
                );

            } catch (error) {

                alert(
                    error.message
                );

            }

        }
    );

}


/* ============================================================
   BUILD FORM DATA
   ============================================================ */

function buildAllocationFormData() {

    const formData =
        new FormData();

    const fields = [

        [
            "num_sections",
            "numSections"
        ],

        [
            "num_subjects",
            "numSubjects"
        ],

        [
            "sections_per_faculty",
            "sectionsPerFaculty"
        ],

        [
            "max_subjects_per_faculty",
            "maxSubjectsPerFaculty"
        ],

        [
            "dean_max_sections",
            "deanMaxSections"
        ],

        [
            "hod_max_sections",
            "hodMaxSections"
        ],

        [
            "high_exp_threshold",
            "highExpThreshold"
        ],

        [
            "weight_pref",
            "weightPref"
        ],

        [
            "weight_exp",
            "weightExp"
        ],

        [
            "weight_skill",
            "weightSkill"
        ],

        [
            "weight_qual",
            "weightQual"
        ]

    ];

    fields.forEach(
        ([backendName, elementId]) => {

            const element =
                document.getElementById(
                    elementId
                );

            if (element) {

                let value =
                    element.value;

                if (
                    elementId.includes(
                        "weight"
                    )
                ) {

                    value =
                        Number(value) /
                        100;

                }

                formData.append(
                    backendName,
                    value
                );

            }

        }
    );

    const prefFile =
        document.getElementById(
            "filePref"
        );

    const expFile =
        document.getElementById(
            "fileExp"
        );

    const courseFile =
        document.getElementById(
            "fileCourse"
        );

    if (
        prefFile &&
        prefFile.files.length
    ) {

        formData.append(
            "pref_file",
            prefFile.files[0]
        );

    }

    if (
        expFile &&
        expFile.files.length
    ) {

        formData.append(
            "exp_file",
            expFile.files[0]
        );

    }

    if (
        courseFile &&
        courseFile.files.length
    ) {

        formData.append(
            "course_file",
            courseFile.files[0]
        );

    }

    return formData;

}


/* ============================================================
   AUTHORIZATION HEADERS
   ============================================================ */

function getAuthHeaders() {

    if (!facultyToken) {
        return {};
    }

    return {
        "Authorization":
            "Bearer " +
            facultyToken
    };

}


/* ============================================================
   VALIDATION
   ============================================================ */

function initializeValidation() {

    const button =
        document.getElementById(
            "btnValidate"
        );

    if (!button) {
        return;
    }

    button.addEventListener(
        "click",
        async () => {

            const empty =
                document.getElementById(
                    "emptyState"
                );

            const loading =
                document.getElementById(
                    "loadingState"
                );

            const results =
                document.getElementById(
                    "resultsContent"
                );

            const errorBox =
                document.getElementById(
                    "errorBox"
                );

            if (empty) {
                empty.classList.add(
                    "hidden"
                );
            }

            if (results) {
                results.classList.add(
                    "hidden"
                );
            }

            if (errorBox) {
                errorBox.classList.add(
                    "hidden"
                );
            }

            if (loading) {
                loading.classList.remove(
                    "hidden"
                );
            }

            const original =
                button.innerHTML;

            button.disabled = true;

            button.innerHTML =
                '<i class="fa-solid fa-spinner fa-spin"></i> Validating...';

            try {

                const response =
                    await fetch(
                        "/api/validate",
                        {
                            method: "POST",

                            headers:
                                getAuthHeaders(),

                            body:
                                buildAllocationFormData()
                        }
                    );

                const data =
                    await response.json();

                if (
                    response.status ===
                    401
                ) {

                    handleUnauthorized();

                    return;
                }

                if (!response.ok) {

                    displayError(
                        data,
                        "Validation Failed"
                    );

                    return;
                }

                displayValidationSuccess(
                    data
                );

            } catch (error) {

                displayError(
                    {
                        message:
                            error.message
                    },
                    "Validation Failed"
                );

            } finally {

                button.disabled = false;

                button.innerHTML =
                    original;

                if (loading) {

                    loading.classList.add(
                        "hidden"
                    );

                }

            }

        }
    );

}


/* ============================================================
   VALIDATION SUCCESS
   ============================================================ */

function displayValidationSuccess(
    data
) {

    const empty =
        document.getElementById(
            "emptyState"
        );

    const results =
        document.getElementById(
            "resultsContent"
        );

    const errorBox =
        document.getElementById(
            "errorBox"
        );

    if (empty) {
        empty.classList.add(
            "hidden"
        );
    }

    if (errorBox) {
        errorBox.classList.add(
            "hidden"
        );
    }

    if (results) {
        results.classList.remove(
            "hidden"
        );
    }

    const aiContent =
        document.getElementById(
            "aiExplanationContent"
        );

    if (aiContent) {

        aiContent.innerHTML =
            "<h3>Validation Successful</h3>" +
            "<p>" +
            escapeHtml(
                data.message ||
                "Data validation passed successfully."
            ) +
            "</p>";

    }

}


/* ============================================================
   ALLOCATION
   ============================================================ */

function initializeAllocation() {

    const form =
        document.getElementById(
            "allocationForm"
        );

    if (!form) {
        return;
    }

    form.addEventListener(
        "submit",
        async event => {

            event.preventDefault();

            const button =
                document.getElementById(
                    "btnGenerate"
                );

            const empty =
                document.getElementById(
                    "emptyState"
                );

            const loading =
                document.getElementById(
                    "loadingState"
                );

            const results =
                document.getElementById(
                    "resultsContent"
                );

            const errorBox =
                document.getElementById(
                    "errorBox"
                );

            const weightsTotal =
                getWeightTotal();

            if (
                weightsTotal !==
                100
            ) {

                displayError(
                    {
                        message:
                            "Scoring weights must total 100%."
                    },
                    "Invalid Weights"
                );

                return;
            }

            if (empty) {
                empty.classList.add(
                    "hidden"
                );
            }

            if (results) {
                results.classList.add(
                    "hidden"
                );
            }

            if (errorBox) {
                errorBox.classList.add(
                    "hidden"
                );
            }

            if (loading) {
                loading.classList.remove(
                    "hidden"
                );
            }

            const original =
                button.innerHTML;

            button.disabled = true;

            button.innerHTML =
                '<i class="fa-solid fa-spinner fa-spin"></i> Generating...';

            try {

                const response =
                    await fetch(
                        "/api/allocate",
                        {
                            method: "POST",

                            headers:
                                getAuthHeaders(),

                            body:
                                buildAllocationFormData()
                        }
                    );

                const data =
                    await response.json();

                if (
                    response.status ===
                    401
                ) {

                    handleUnauthorized();

                    return;
                }

                if (!response.ok) {

                    displayError(
                        data,
                        "Allocation Failed"
                    );

                    return;
                }

                displayAllocationResults(
                    data
                );

            } catch (error) {

                console.error(
                    error
                );

                displayError(
                    {
                        message:
                            error.message
                    },
                    "Allocation Failed"
                );

            } finally {

                button.disabled = false;

                button.innerHTML =
                    original;

                if (loading) {

                    loading.classList.add(
                        "hidden"
                    );

                }

            }

        }
    );

}


/* ============================================================
   WEIGHT TOTAL HELPER
   ============================================================ */

function getWeightTotal() {

    const ids = [

        "weightPref",
        "weightExp",
        "weightSkill",
        "weightQual"

    ];

    let total = 0;

    ids.forEach(
        id => {

            const element =
                document.getElementById(
                    id
                );

            if (element) {

                total +=
                    Number(
                        element.value
                    ) || 0;

            }

        }
    );

    return total;

}


/* ============================================================
   UNAUTHORIZED
   ============================================================ */

function handleUnauthorized() {

    localStorage.removeItem(
        "facultyToken"
    );

    localStorage.removeItem(
        "facultyId"
    );

    facultyToken = null;

    currentFacultyId = null;

    alert(
        "Your login session has expired. Please login again."
    );

    showLogin();

}


/* ============================================================
   DISPLAY ERROR
   ============================================================ */

function displayError(
    data,
    title
) {

    const errorBox =
        document.getElementById(
            "errorBox"
        );

    const errorTitle =
        document.getElementById(
            "errorTitle"
        );

    const errorMessage =
        document.getElementById(
            "errorMessage"
        );

    const errorDetails =
        document.getElementById(
            "errorDetails"
        );

    if (errorBox) {

        errorBox.classList.remove(
            "hidden"
        );

    }

    if (errorTitle) {

        errorTitle.textContent =
            title;

    }

    if (errorMessage) {

        errorMessage.textContent =
            data.message ||
            data.detail ||
            "An error occurred.";

    }

    if (errorDetails) {

        errorDetails.innerHTML = "";

        if (
            data.details &&
            Array.isArray(
                data.details
            )
        ) {

            data.details.forEach(
                detail => {

                    const li =
                        document.createElement(
                            "li"
                        );

                    li.textContent =
                        typeof detail ===
                        "string"
                            ?
                            detail
                            :
                            JSON.stringify(
                                detail
                            );

                    errorDetails.appendChild(
                        li
                    );

                }
            );

        }

    }

}


/* ============================================================
   DISPLAY ALLOCATION RESULTS
   ============================================================ */

function displayAllocationResults(
    data
) {

    const results =
        document.getElementById(
            "resultsContent"
        );

    const empty =
        document.getElementById(
            "emptyState"
        );

    if (empty) {

        empty.classList.add(
            "hidden"
        );

    }

    if (results) {

        results.classList.remove(
            "hidden"
        );

    }

    const summary =
        data.summary ||
        data.statistics ||
        data.metrics ||
        {};

    setText(
        "resSections",
        summary.num_sections ||
        summary.sections ||
        data.num_sections ||
        "-"
    );

    setText(
        "resSubjects",
        summary.num_subjects ||
        summary.subjects ||
        data.num_subjects ||
        "-"
    );

    setText(
        "resFacReq",
        summary.faculty_required_per_subject ||
        summary.faculty_required ||
        "-"
    );

    if (
        summary.average_score !==
        undefined
    ) {

        setText(
            "resAvgScore",
            Number(
                summary.average_score
            ).toFixed(2)
        );

    } else {

        setText(
            "resAvgScore",
            "-"
        );

    }

    renderAllocationTables(
        data
    );

    renderAIExplanation(
        data
    );

    renderExecutionTrace(
        data
    );

}


/* ============================================================
   RENDER TABLES
   ============================================================ */

function renderAllocationTables(
    data
) {

    const matrixContainer =
        document.getElementById(
            "matrixTableContainer"
        );

    const facultyContainer =
        document.getElementById(
            "facultyTableContainer"
        );

    const allocation =
        data.allocation ||
        data.allocations ||
        data.result ||
        [];

    if (
        matrixContainer &&
        Array.isArray(allocation) &&
        allocation.length
    ) {

        matrixContainer.innerHTML =
            createTable(
                allocation
            );

    } else if (matrixContainer) {

        matrixContainer.innerHTML =
            "<p>No allocation data available.</p>";

    }

    if (
        facultyContainer &&
        Array.isArray(allocation) &&
        allocation.length
    ) {

        facultyContainer.innerHTML =
            createTable(
                allocation
            );

    } else if (facultyContainer) {

        facultyContainer.innerHTML =
            "<p>No faculty data available.</p>";

    }

}


/* ============================================================
   CREATE TABLE
   ============================================================ */

function createTable(
    rows
) {

    if (!rows.length) {

        return (
            "<p>No allocation data available.</p>"
        );

    }

    const first =
        rows[0];

    if (
        typeof first !==
            "object" ||
        first === null
    ) {

        return (
            "<pre>" +
            escapeHtml(
                JSON.stringify(
                    rows,
                    null,
                    2
                )
            ) +
            "</pre>"
        );

    }

    const headers =
        Object.keys(
            first
        );

    let html =
        '<table class="data-table">';

    html +=
        "<thead><tr>";

    headers.forEach(
        header => {

            html +=
                "<th>" +
                escapeHtml(
                    formatHeader(
                        header
                    )
                ) +
                "</th>";

        }
    );

    html +=
        "</tr></thead>";

    html +=
        "<tbody>";

    rows.forEach(
        row => {

            html +=
                "<tr>";

            headers.forEach(
                header => {

                    let value =
                        row[header];

                    if (
                        value === null ||
                        value === undefined
                    ) {

                        value = "-";

                    }

                    if (
                        typeof value ===
                        "object"
                    ) {

                        value =
                            JSON.stringify(
                                value
                            );

                    }

                    html +=
                        "<td>" +
                        escapeHtml(
                            String(value)
                        ) +
                        "</td>";

                }
            );

            html +=
                "</tr>";

        }
    );

    html +=
        "</tbody></table>";

    return html;

}


/* ============================================================
   AI EXPLANATION
   ============================================================ */

function renderAIExplanation(
    data
) {

    const container =
        document.getElementById(
            "aiExplanationContent"
        );

    if (!container) {
        return;
    }

    const explanation =
        data.ai_explanation ||
        data.explanation ||
        data.agent_explanation ||
        "Allocation completed using the configured constraints and scoring weights.";

    container.innerHTML =
        "<h3>AI Agent Explanation</h3>" +
        "<p>" +
        escapeHtml(
            typeof explanation ===
            "string"
                ?
                explanation
                :
                JSON.stringify(
                    explanation,
                    null,
                    2
                )
        ) +
        "</p>";

}


/* ============================================================
   EXECUTION TRACE
   ============================================================ */

function renderExecutionTrace(
    data
) {

    const container =
        document.getElementById(
            "traceTimeline"
        );

    if (!container) {
        return;
    }

    const trace =
        data.execution_trace ||
        data.steps ||
        data.trace ||
        [];

    if (
        !Array.isArray(trace) ||
        !trace.length
    ) {

        container.innerHTML =
            "<div class='trace-item'>" +
            "<span class='trace-number'>1</span>" +
            "<div>" +
            "<strong>Allocation completed</strong>" +
            "<p>Validation → Scoring → Optimization → Excel Export</p>" +
            "</div>" +
            "</div>";

        return;

    }

    container.innerHTML = "";

    trace.forEach(
        (step, index) => {

            const div =
                document.createElement(
                    "div"
                );

            div.className =
                "trace-item";

            const text =
                typeof step ===
                "string"
                    ?
                    step
                    :
                    JSON.stringify(
                        step
                    );

            div.innerHTML =
                "<span class='trace-number'>" +
                (index + 1) +
                "</span>" +
                "<div>" +
                "<strong>Step " +
                (index + 1) +
                "</strong>" +
                "<p>" +
                escapeHtml(
                    text
                ) +
                "</p>" +
                "</div>";

            container.appendChild(
                div
            );

        }
    );

}


/* ============================================================
   TABS
   ============================================================ */

function initializeTabs() {

    const tabButtons =
        document.querySelectorAll(
            ".tab-btn"
        );

    const tabPanes =
        document.querySelectorAll(
            ".tab-pane"
        );

    tabButtons.forEach(
        button => {

            button.addEventListener(
                "click",
                () => {

                    const target =
                        button.dataset.tab;

                    tabButtons.forEach(
                        item => {

                            item.classList.remove(
                                "active"
                            );

                        }
                    );

                    tabPanes.forEach(
                        pane => {

                            pane.classList.remove(
                                "active"
                            );

                        }
                    );

                    button.classList.add(
                        "active"
                    );

                    const targetPane =
                        document.getElementById(
                            target
                        );

                    if (targetPane) {

                        targetPane.classList.add(
                            "active"
                        );

                    }

                }
            );

        }
    );

}


/* ============================================================
   HELPERS
   ============================================================ */

function setText(
    id,
    value
) {

    const element =
        document.getElementById(
            id
        );

    if (element) {

        element.textContent =
            value;

    }

}


function formatHeader(
    header
) {

    return String(header)
        .replace(
            /_/g,
            " "
        )
        .replace(
            /\b\w/g,
            char =>
                char.toUpperCase()
        );

}


function escapeHtml(
    value
) {

    return String(value)
        .replace(
            /&/g,
            "&amp;"
        )
        .replace(
            /</g,
            "&lt;"
        )
        .replace(
            />/g,
            "&gt;"
        )
        .replace(
            /"/g,
            "&quot;"
        )
        .replace(
            /'/g,
            "&#039;"
        );

}