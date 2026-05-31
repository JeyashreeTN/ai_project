<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Document Summarization - EduCraft</title>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        :root {
            --primary: #6366f1;
            --primary-dark: #4f46e5;
            --secondary: #8b5cf6;
            --accent: #ec4899;
            --success: #10b981;
            --warning: #f59e0b;
            --danger: #ef4444;
            --info: #3b82f6;
            --dark: #1e293b;
            --gray: #64748b;
            --light-gray: #f1f5f9;
            --white: #ffffff;
            --shadow-sm: 0 1px 2px 0 rgb(0 0 0 / 0.05);
            --shadow-md: 0 4px 6px -1px rgb(0 0 0 / 0.1);
            --shadow-lg: 0 10px 15px -3px rgb(0 0 0 / 0.1);
            --shadow-xl: 0 20px 25px -5px rgb(0 0 0 / 0.1);
            --shadow-2xl: 0 25px 50px -12px rgb(0 0 0 / 0.25);
        }

        body {
            font-family: 'Inter', sans-serif;
            background: linear-gradient(135deg, rgba(99, 102, 241, 0.1) 0%, rgba(139, 92, 246, 0.1) 100%),
                        url('https://images.unsplash.com/photo-1456513080510-7bf3a84b82f8?ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxwaG90by1wYWdlfHx8fGVufDB8fHx8fA%3D%3D&auto=format&fit=crop&w=2070&q=80') center/cover no-repeat fixed;
            min-height: 100vh;
            display: flex;
            flex-direction: column;
        }

        /* Header */
        .header {
            background: rgba(255, 255, 255, 0.95);
            backdrop-filter: blur(10px);
            padding: 20px 0;
            box-shadow: 0 2px 20px rgba(0, 0, 0, 0.1);
            position: sticky;
            top: 0;
            z-index: 100;
        }

        .header-content {
            max-width: 1200px;
            margin: 0 auto;
            padding: 0 30px;
            display: flex;
            align-items: center;
            justify-content: space-between;
        }

        .header-left {
            display: flex;
            align-items: center;
            gap: 20px;
        }

        .back-btn {
            width: 40px;
            height: 40px;
            background: var(--light-gray);
            border: none;
            border-radius: 10px;
            display: flex;
            align-items: center;
            justify-content: center;
            cursor: pointer;
            transition: all 0.3s ease;
            color: var(--gray);
            text-decoration: none;
        }

        .back-btn:hover {
            background: var(--primary);
            color: var(--white);
            transform: translateX(-3px);
        }

        .page-title {
            font-size: 28px;
            font-weight: 700;
            color: var(--dark);
            display: flex;
            align-items: center;
            gap: 12px;
        }

        .page-title i {
            color: var(--primary);
            font-size: 24px;
        }

        .user-info {
            display: flex;
            align-items: center;
            gap: 12px;
            padding: 8px 16px;
            background: var(--light-gray);
            border-radius: 12px;
        }

        .user-avatar {
            width: 36px;
            height: 36px;
            background: linear-gradient(135deg, var(--primary) 0%, var(--secondary) 100%);
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            color: var(--white);
            font-weight: 600;
            font-size: 14px;
        }

        .user-name {
            font-weight: 500;
            color: var(--dark);
            font-size: 14px;
        }

        /* Main Content */
        .main-content {
            flex: 1;
            max-width: 1200px;
            margin: 0 auto;
            padding: 40px 30px;
            width: 100%;
        }

        /* Upload Section */
        .upload-section {
            background: rgba(255, 255, 255, 0.95);
            backdrop-filter: blur(10px);
            border-radius: 24px;
            padding: 40px;
            box-shadow: var(--shadow-2xl);
            margin-bottom: 30px;
            animation: slideUp 0.6s ease-out;
        }

        @keyframes slideUp {
            from {
                opacity: 0;
                transform: translateY(30px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }

        .section-header {
            text-align: center;
            margin-bottom: 40px;
        }

        .section-title {
            font-size: 32px;
            font-weight: 700;
            color: var(--dark);
            margin-bottom: 12px;
        }

        .section-subtitle {
            color: var(--gray);
            font-size: 16px;
            line-height: 1.6;
        }

        /* Upload Area */
        .upload-area {
            border: 3px dashed var(--light-gray);
            border-radius: 20px;
            padding: 60px 40px;
            text-align: center;
            transition: all 0.3s ease;
            position: relative;
            background: linear-gradient(135deg, rgba(99, 102, 241, 0.02) 0%, rgba(139, 92, 246, 0.02) 100%);
            cursor: pointer;
        }

        .upload-area.dragover {
            border-color: var(--primary);
            background: linear-gradient(135deg, rgba(99, 102, 241, 0.05) 0%, rgba(139, 92, 246, 0.05) 100%);
            transform: scale(1.02);
        }

        .upload-area:hover {
            border-color: var(--primary);
            background: linear-gradient(135deg, rgba(99, 102, 241, 0.03) 0%, rgba(139, 92, 246, 0.03) 100%);
        }

        .upload-icon {
            width: 100px;
            height: 100px;
            background: linear-gradient(135deg, var(--primary) 0%, var(--secondary) 100%);
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            margin: 0 auto 24px;
            font-size: 40px;
            color: var(--white);
            animation: pulse 2s ease-in-out infinite;
        }

        @keyframes pulse {
            0%, 100% { transform: scale(1); }
            50% { transform: scale(1.05); }
        }

        .upload-text {
            font-size: 20px;
            font-weight: 600;
            color: var(--dark);
            margin-bottom: 8px;
        }

        .upload-subtext {
            color: var(--gray);
            font-size: 14px;
            margin-bottom: 24px;
        }

        .file-input {
            display: none;
        }

        .browse-btn {
            padding: 12px 32px;
            background: linear-gradient(135deg, var(--primary) 0%, var(--secondary) 100%);
            color: var(--white);
            border: none;
            border-radius: 12px;
            font-size: 16px;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s ease;
            display: inline-flex;
            align-items: center;
            gap: 8px;
        }

        .browse-btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 10px 20px rgba(99, 102, 241, 0.3);
        }

        /* File Types */
        .file-types {
            display: flex;
            justify-content: center;
            gap: 20px;
            margin-top: 30px;
        }

        .file-type {
            display: flex;
            align-items: center;
            gap: 8px;
            padding: 8px 16px;
            background: var(--light-gray);
            border-radius: 8px;
            font-size: 14px;
            color: var(--gray);
            transition: all 0.3s ease;
        }

        .file-type:hover {
            background: var(--primary);
            color: var(--white);
            transform: translateY(-2px);
        }

        .file-type i {
            font-size: 18px;
        }

        /* File Preview */
        .file-preview {
            display: none;
            background: linear-gradient(135deg, rgba(99, 102, 241, 0.05) 0%, rgba(139, 92, 246, 0.05) 100%);
            border-radius: 16px;
            padding: 24px;
            margin-top: 30px;
            border: 2px solid var(--primary);
            animation: slideIn 0.3s ease-out;
        }

        @keyframes slideIn {
            from {
                opacity: 0;
                transform: translateY(-10px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }

        .file-preview.active {
            display: block;
        }

        .file-info {
            display: flex;
            align-items: center;
            justify-content: space-between;
        }

        .file-details {
            display: flex;
            align-items: center;
            gap: 16px;
        }

        .file-icon {
            width: 60px;
            height: 60px;
            background: var(--white);
            border-radius: 12px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 24px;
            color: var(--primary);
            box-shadow: var(--shadow-md);
        }

        .file-meta h4 {
            font-size: 18px;
            font-weight: 600;
            color: var(--dark);
            margin-bottom: 4px;
        }

        .file-meta p {
            font-size: 14px;
            color: var(--gray);
        }

        .remove-file {
            width: 36px;
            height: 36px;
            background: rgba(239, 68, 68, 0.1);
            border: none;
            border-radius: 8px;
            color: var(--danger);
            cursor: pointer;
            transition: all 0.3s ease;
            font-size: 16px;
        }

        .remove-file:hover {
            background: var(--danger);
            color: var(--white);
            transform: scale(1.1);
        }

        /* Options Section */
        .options-section {
            background: rgba(255, 255, 255, 0.95);
            backdrop-filter: blur(10px);
            border-radius: 24px;
            padding: 30px;
            box-shadow: var(--shadow-xl);
            margin-bottom: 30px;
        }

        .options-title {
            font-size: 20px;
            font-weight: 600;
            color: var(--dark);
            margin-bottom: 20px;
        }

        .options-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
        }

        .option-card {
            padding: 20px;
            background: var(--light-gray);
            border-radius: 12px;
            transition: all 0.3s ease;
            cursor: pointer;
            border: 2px solid transparent;
        }

        .option-card:hover {
            border-color: var(--primary);
            transform: translateY(-2px);
            box-shadow: var(--shadow-md);
        }

        .option-card.selected {
            background: linear-gradient(135deg, rgba(99, 102, 241, 0.1) 0%, rgba(139, 92, 246, 0.1) 100%);
            border-color: var(--primary);
        }

        .option-header {
            display: flex;
            align-items: center;
            gap: 12px;
            margin-bottom: 8px;
        }

        .option-icon {
            width: 40px;
            height: 40px;
            background: var(--white);
            border-radius: 8px;
            display: flex;
            align-items: center;
            justify-content: center;
            color: var(--primary);
            font-size: 18px;
        }

        .option-title {
            font-weight: 600;
            color: var(--dark);
            font-size: 16px;
        }

        .option-description {
            font-size: 13px;
            color: var(--gray);
            line-height: 1.4;
        }

        /* Action Buttons */
        .action-buttons {
            display: flex;
            gap: 16px;
            justify-content: center;
            margin-top: 30px;
        }

        .submit-btn {
            padding: 14px 40px;
            background: linear-gradient(135deg, var(--primary) 0%, var(--secondary) 100%);
            color: var(--white);
            border: none;
            border-radius: 12px;
            font-size: 16px;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s ease;
            display: inline-flex;
            align-items: center;
            gap: 8px;
            position: relative;
            overflow: hidden;
        }

        .submit-btn::before {
            content: '';
            position: absolute;
            top: 0;
            left: -100%;
            width: 100%;
            height: 100%;
            background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.2), transparent);
            transition: left 0.5s ease;
        }

        .submit-btn:hover::before {
            left: 100%;
        }

        .submit-btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 10px 20px rgba(99, 102, 241, 0.3);
        }

        .submit-btn:disabled {
            opacity: 0.6;
            cursor: not-allowed;
            transform: none;
        }

        .clear-btn {
            padding: 14px 40px;
            background: var(--white);
            color: var(--gray);
            border: 2px solid var(--light-gray);
            border-radius: 12px;
            font-size: 16px;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s ease;
        }

        .clear-btn:hover {
            border-color: var(--danger);
            color: var(--danger);
            background: rgba(239, 68, 68, 0.05);
        }

        /* Progress Bar */
        .progress-container {
            display: none;
            margin-top: 30px;
        }

        .progress-container.active {
            display: block;
        }

        .progress-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 12px;
        }

        .progress-title {
            font-weight: 600;
            color: var(--dark);
        }

        .progress-percentage {
            color: var(--primary);
            font-weight: 600;
        }

        .progress-bar {
            height: 8px;
            background: var(--light-gray);
            border-radius: 4px;
            overflow: hidden;
        }

        .progress-fill {
            height: 100%;
            background: linear-gradient(90deg, var(--primary) 0%, var(--secondary) 100%);
            width: 0;
            transition: width 0.3s ease;
            border-radius: 4px;
        }

        /* Recent Files */
        .recent-section {
            background: rgba(255, 255, 255, 0.95);
            backdrop-filter: blur(10px);
            border-radius: 24px;
            padding: 30px;
            box-shadow: var(--shadow-xl);
        }

        .recent-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 20px;
        }

        .recent-title {
            font-size: 20px;
            font-weight: 600;
            color: var(--dark);
        }

        .view-all-btn {
            color: var(--primary);
            text-decoration: none;
            font-size: 14px;
            font-weight: 500;
            transition: color 0.3s ease;
        }

        .view-all-btn:hover {
            color: var(--primary-dark);
            text-decoration: underline;
        }

        .recent-files {
            display: grid;
            gap: 12px;
        }

        .recent-file {
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 16px;
            background: var(--light-gray);
            border-radius: 12px;
            transition: all 0.3s ease;
            cursor: pointer;
        }

        .recent-file:hover {
            background: linear-gradient(135deg, rgba(99, 102, 241, 0.05) 0%, rgba(139, 92, 246, 0.05) 100%);
            transform: translateX(5px);
        }

        .recent-file-info {
            display: flex;
            align-items: center;
            gap: 12px;
        }

        .recent-file-icon {
            width: 40px;
            height: 40px;
            background: var(--white);
            border-radius: 8px;
            display: flex;
            align-items: center;
            justify-content: center;
            color: var(--primary);
            font-size: 16px;
        }

        .recent-file-details h5 {
            font-size: 14px;
            font-weight: 600;
            color: var(--dark);
            margin-bottom: 2px;
        }

        .recent-file-details p {
            font-size: 12px;
            color: var(--gray);
        }

        .recent-file-date {
            font-size: 12px;
            color: var(--gray);
        }

        /* Loading Spinner */
        .spinner {
            display: none;
            width: 20px;
            height: 20px;
            border: 2px solid rgba(255, 255, 255, 0.3);
            border-top-color: white;
            border-radius: 50%;
            animation: spin 0.8s linear infinite;
        }

        @keyframes spin {
            to { transform: rotate(360deg); }
        }

        .submit-btn.loading .btn-text {
            display: none;
        }

        .submit-btn.loading .spinner {
            display: inline-block;
        }

        /* Responsive Design */
        @media (max-width: 768px) {
            .header-content {
                padding: 0 20px;
            }

            .main-content {
                padding: 20px;
            }

            .upload-section {
                padding: 30px 20px;
            }

            .upload-area {
                padding: 40px 20px;
            }

            .file-types {
                flex-wrap: wrap;
            }

            .options-grid {
                grid-template-columns: 1fr;
            }

            .action-buttons {
                flex-direction: column;
            }

            .submit-btn,
            .clear-btn {
                width: 100%;
            }

            .page-title {
                font-size: 24px;
            }

            .section-title {
                font-size: 28px;
            }
        }

        /* Toast Notification */
        .toast {
            position: fixed;
            bottom: 30px;
            right: 30px;
            padding: 16px 24px;
            background: var(--white);
            border-radius: 12px;
            box-shadow: var(--shadow-2xl);
            display: flex;
            align-items: center;
            gap: 12px;
            transform: translateX(400px);
            transition: transform 0.3s ease;
            z-index: 1000;
        }

        .toast.show {
            transform: translateX(0);
        }

        .toast-icon {
            width: 24px;
            height: 24px;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 12px;
            color: var(--white);
        }

        .toast-icon.success {
            background: var(--success);
        }

        .toast-icon.error {
            background: var(--danger);
        }

        .toast-icon.info {
            background: var(--info);
        }

        .toast-message {
            font-size: 14px;
            font-weight: 500;
            color: var(--dark);
        }
    </style>
</head>
<body>
    <!-- Header -->
    <header class="header">
        <div class="header-content">
            <div class="header-left">
                <a href="{{ url_for('dashboard') }}" class="back-btn">
                    <i class="fas fa-arrow-left"></i>
                </a>
                <h1 class="page-title">
                    <i class="fas fa-file-alt"></i>
                    Document Summarization
                </h1>
            </div>
            <div class="user-info">
                <div class="user-avatar">{{ username[0]|upper }}</div>
                <span class="user-name">{{ username }}</span>
            </div>
        </div>
    </header>

    <!-- Main Content -->
    <main class="main-content">
        <!-- Upload Section -->
        <section class="upload-section">
            <div class="section-header">
                <h2 class="section-title">Upload Your Document</h2>
                <p class="section-subtitle">Transform your documents into concise, easy-to-understand summaries with AI-powered technology</p>
            </div>

            <form method="POST" enctype="multipart/form-data" id="uploadForm">
                <div class="upload-area" id="uploadArea">
                    <div class="upload-icon">
                        <i class="fas fa-cloud-upload-alt"></i>
                    </div>
                    <h3 class="upload-text">Drag & Drop your file here</h3>
                    <p class="upload-subtext">or click to browse from your computer</p>
                    <input type="file" name="file" id="file" class="file-input" accept=".pdf,.docx,.pptx" required>
                    <button type="button" class="browse-btn" onclick="document.getElementById('file').click()">
                        <i class="fas fa-folder-open"></i>
                        Browse Files
                    </button>
                </div>

                <!-- File Preview -->
                <div class="file-preview" id="filePreview">
                    <div class="file-info">
                        <div class="file-details">
                            <div class="file-icon" id="fileIcon">
                                <i class="fas fa-file"></i>
                            </div>
                            <div class="file-meta">
                                <h4 id="fileName">document.pdf</h4>
                                <p id="fileSize">2.5 MB</p>
                            </div>
                        </div>
                        <button type="button" class="remove-file" onclick="removeFile()">
                            <i class="fas fa-times"></i>
                        </button>
                    </div>
                </div>

                <!-- File Types -->
                <div class="file-types">
                    <div class="file-type">
                        <i class="fas fa-file-pdf" style="color: #dc2626;"></i>
                        <span>PDF</span>
                    </div>
                    <div class="file-type">
                        <i class="fas fa-file-word" style="color: #2563eb;"></i>
                        <span>DOCX</span>
                    </div>
                    <div class="file-type">
                        <i class="fas fa-file-powerpoint" style="color: #ea580c;"></i>
                        <span>PPTX</span>
                    </div>
                </div>
            </form>
        </section>

        <!-- Options Section -->
        <section class="options-section">
            <h3 class="options-title">Summarization Options</h3>
            <div class="options-grid">
                <div class="option-card" onclick="selectOption(this, 'brief')">
                    <div class="option-header">
                        <div class="option-icon">
                            <i class="fas fa-compress"></i>
                        </div>
                        <span class="option-title">Brief Summary</span>
                    </div>
                    <p class="option-description">Quick overview with key points only</p>
                </div>
                <div class="option-card selected" onclick="selectOption(this, 'detailed')">
                    <div class="option-header">
                        <div class="option-icon">
                            <i class="fas fa-list-ul"></i>
                        </div>
                        <span class="option-title">Detailed Summary</span>
                    </div>
                    <p class="option-description">Comprehensive summary with main ideas</p>
                </div>
                <div class="option-card" onclick="selectOption(this, 'bullet')">
                    <div class="option-header">
                        <div class="option-icon">
                            <i class="fas fa-list"></i>
                        </div>
                        <span class="option-title">Bullet Points</span>
                    </div>
                    <p class="option-description">Key points in bullet format</p>
                </div>
                <div class="option-card" onclick="selectOption(this, 'executive')">
                    <div class="option-header">
                        <div class="option-icon">
                            <i class="fas fa-briefcase"></i>
                        </div>
                        <span class="option-title">Executive Summary</span>
                    </div>
                    <p class="option-description">Professional summary for reports</p>
                </div>
            </div>
        </section>

        <!-- Action Buttons -->
        <div class="action-buttons">
            <button type="submit" form="uploadForm" class="submit-btn" id="submitBtn">
                <span class="btn-text">
                    <i class="fas fa-magic"></i>
                    Generate Summary
                </span>
                <div class="spinner"></div>
            </button>
            <button type="button" class="clear-btn" onclick="clearAll()">
                <i class="fas fa-redo"></i>
                Clear All
            </button>
        </div>

        <!-- Progress Bar -->
        <div class="progress-container" id="progressContainer">
            <div class="progress-header">
                <span class="progress-title">Processing your document...</span>
                <span class="progress-percentage" id="progressPercentage">0%</span>
            </div>
            <div class="progress-bar">
                <div class="progress-fill" id="progressFill"></div>
            </div>
        </div>

        <!-- Recent Files -->
        <section class="recent-section">
            <div class="recent-header">
                <h3 class="recent-title">Recent Summaries</h3>
                <a href="#" class="view-all-btn">View All</a>
            </div>
            <div class="recent-files">
                <div class="recent-file">
                    <div class="recent-file-info">
                        <div class="recent-file-icon">
                            <i class="fas fa-file-pdf" style="color: #dc2626;"></i>
                        </div>
                        <div class="recent-file-details">
                            <h5>Research Paper.pdf</h5>
                            <p>Summarized 2 days ago</p>
                        </div>
                    </div>
                    <span class="recent-file-date">Dec 15, 2023</span>
                </div>
                <div class="recent-file">
                    <div class="recent-file-info">
                        <div class="recent-file-icon">
                            <i class="fas fa-file-word" style="color: #2563eb;"></i>
                        </div>
                        <div class="recent-file-details">
                            <h5>Lecture Notes.docx</h5>
                            <p>Summarized 5 days ago</p>
                        </div>
                    </div>
                    <span class="recent-file-date">Dec 12, 2023</span>
                </div>
                <div class="recent-file">
                    <div class="recent-file-info">
                        <div class="recent-file-icon">
                            <i class="fas fa-file-powerpoint" style="color: #ea580c;"></i>
                        </div>
                        <div class="recent-file-details">
                            <h5>Presentation.pptx</h5>
                            <p>Summarized 1 week ago</p>
                        </div>
                    </div>
                    <span class="recent-file-date">Dec 8, 2023</span>
                </div>
            </div>
        </section>
    </main>

    <!-- Toast Notification -->
    <div class="toast" id="toast">
        <div class="toast-icon" id="toastIcon">
            <i class="fas fa-check"></i>
        </div>
        <span class="toast-message" id="toastMessage">File uploaded successfully!</span>
    </div>

    <script>
        // File upload handling
        const uploadArea = document.getElementById('uploadArea');
        const fileInput = document.getElementById('file');
        const filePreview = document.getElementById('filePreview');
        const uploadForm = document.getElementById('uploadForm');
        let selectedOption = 'detailed';

        // Drag and drop
        uploadArea.addEventListener('dragover', (e) => {
            e.preventDefault();
            uploadArea.classList.add('dragover');
        });

        uploadArea.addEventListener('dragleave', () => {
            uploadArea.classList.remove('dragover');
        });

        uploadArea.addEventListener('drop', (e) => {
            e.preventDefault();
            uploadArea.classList.remove('dragover');
            
            const files = e.dataTransfer.files;
            if (files.length > 0) {
                handleFileSelect(files[0]);
            }
        });

        // File input change
        fileInput.addEventListener('change', (e) => {
            if (e.target.files.length > 0) {
                handleFileSelect(e.target.files[0]);
            }
        });

        // Handle file selection
        function handleFileSelect(file) {
            const fileName = file.name;
            const fileSize = (file.size / 1024 / 1024).toFixed(2) + ' MB';
            const fileExtension = fileName.split('.').pop().toLowerCase();
            
            // Update file preview
            document.getElementById('fileName').textContent = fileName;
            document.getElementById('fileSize').textContent = fileSize;
            
            // Update file icon
            const fileIcon = document.getElementById('fileIcon');
            fileIcon.innerHTML = '';
            
            if (fileExtension === 'pdf') {
                fileIcon.innerHTML = '<i class="fas fa-file-pdf" style="color: #dc2626;"></i>';
            } else if (fileExtension === 'docx') {
                fileIcon.innerHTML = '<i class="fas fa-file-word" style="color: #2563eb;"></i>';
            } else if (fileExtension === 'pptx') {
                fileIcon.innerHTML = '<i class="fas fa-file-powerpoint" style="color: #ea580c;"></i>';
            } else {
                fileIcon.innerHTML = '<i class="fas fa-file"></i>';
            }
            
            filePreview.classList.add('active');
            showToast('File selected successfully!', 'success');
        }

        // Remove file
        function removeFile() {
            fileInput.value = '';
            filePreview.classList.remove('active');
            showToast('File removed', 'info');
        }

        // Select summarization option
        function selectOption(element, option) {
            document.querySelectorAll('.option-card').forEach(card => {
                card.classList.remove('selected');
            });
            element.classList.add('selected');
            selectedOption = option;
        }

        // Form submission
        uploadForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            
            if (!fileInput.files.length) {
                showToast('Please select a file first', 'error');
                return;
            }
            
            const submitBtn = document.getElementById('submitBtn');
            const progressContainer = document.getElementById('progressContainer');
            const progressFill = document.getElementById('progressFill');
            const progressPercentage = document.getElementById('progressPercentage');
            
            // Show loading state
            submitBtn.classList.add('loading');
            submitBtn.disabled = true;
            progressContainer.classList.add('active');
            
            // Simulate progress
            let progress = 0;
            const progressInterval = setInterval(() => {
                progress += Math.random() * 15;
                if (progress > 100) progress = 100;
                
                progressFill.style.width = progress + '%';
                progressPercentage.textContent = Math.floor(progress) + '%';
                
                if (progress >= 100) {
                    clearInterval(progressInterval);
                    setTimeout(() => {
                        submitBtn.classList.remove('loading');
                        submitBtn.disabled = false;
                        progressContainer.classList.remove('active');
                        showToast('Summary generated successfully!', 'success');
                        
                        // Reset form
                        uploadForm.reset();
                        filePreview.classList.remove('active');
                        progressFill.style.width = '0%';
                        progressPercentage.textContent = '0%';
                    }, 1000);
                }
            }, 200);
        });

        // Clear all
        function clearAll() {
            uploadForm.reset();
            filePreview.classList.remove('active');
            document.querySelectorAll('.option-card').forEach(card => {
                card.classList.remove('selected');
            });
            document.querySelector('.option-card:nth-child(2)').classList.add('selected');
            showToast('All fields cleared', 'info');
        }

        // Toast notification
        function showToast(message, type = 'success') {
            const toast = document.getElementById('toast');
            const toastIcon = document.getElementById('toastIcon');
            const toastMessage = document.getElementById('toastMessage');
            
            toastMessage.textContent = message;
            toastIcon.className = 'toast-icon ' + type;
            
            if (type === 'success') {
                toastIcon.innerHTML = '<i class="fas fa-check"></i>';
            } else if (type === 'error') {
                toastIcon.innerHTML = '<i class="fas fa-times"></i>';
            } else {
                toastIcon.innerHTML = '<i class="fas fa-info"></i>';
            }
            
            toast.classList.add('show');
            
            setTimeout(() => {
                toast.classList.remove('show');
            }, 3000);
        }

        // Recent file click handlers
        document.querySelectorAll('.recent-file').forEach(file => {
            file.addEventListener('click', function() {
                showToast('Opening previous summary...', 'info');
            });
        });

        // View all button
        document.querySelector('.view-all-btn').addEventListener('click', function(e) {
            e.preventDefault();
            showToast('All summaries view coming soon!', 'info');
        });
    </script>
</body>
</html>