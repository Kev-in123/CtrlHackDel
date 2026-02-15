        // API Configuration
        const API_BASE_URL = 'http://localhost:5000';
        let currentMode = 'youtube';

        function switchInputMode(mode, el) {
            currentMode = mode;

            // Update tab buttons
            document.querySelectorAll('.tab-btn').forEach(btn => {
                btn.classList.remove('active');
            });
            if (el && el.classList) {
                el.classList.add('active');
            }

            // Show/hide input sections
            if (mode === 'youtube') {
                document.getElementById('youtubeInputSection').style.display = 'block';
                document.getElementById('textInputSection').style.display = 'none';
                document.getElementById('quizSection').style.display = 'none';
            } else if (mode === 'text') {
                document.getElementById('youtubeInputSection').style.display = 'none';
                document.getElementById('textInputSection').style.display = 'block';
                document.getElementById('quizSection').style.display = 'none';
            } else if (mode === 'quiz') {
                document.getElementById('youtubeInputSection').style.display = 'none';
                document.getElementById('textInputSection').style.display = 'none';
                document.getElementById('quizSection').style.display = 'block';
                loadQuizQuestions();
            }

            // Reset display
            clearMessages();
            document.getElementById('videoSection').classList.remove('active');
            document.getElementById('emptyState').style.display = 'block';
        }

        async function processText() {
            const text = document.getElementById('textInput').value.trim();
            
            if (!text) {
                showMessage('Please enter some text to process');
                return;
            }

            clearMessages();
            showMessage('Processing your text...', 'success');
            
            try {
                const response = await fetch(`${API_BASE_URL}/api/process-text`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({ text })
                });
                
                const data = await response.json();
                
                if (response.ok && data.success) {
                    showMessage(data.message, 'success');
                    document.getElementById('emptyState').style.display = 'none';
                } else {
                    showMessage(data.error || 'Failed to process text', 'error');
                }
            } catch (error) {
                showMessage(`Error: ${error.message}`, 'error');
            }
        }

        // Load quiz questions and display them
        async function loadQuizQuestions() {
            try {
                const response = await fetch(`${API_BASE_URL}/files/questions.json`);
                if (!response.ok) {
                    document.getElementById('quizContent').innerHTML = '<p style="color: red; text-align: center;">No questions available. Please process a video or text first.</p>';
                    return;
                }
                const questions = await response.json();
                if (!Array.isArray(questions) || questions.length === 0) {
                    document.getElementById('quizContent').innerHTML = '<p style="color: red; text-align: center;">No questions available.</p>';
                    return;
                }
                displayQuiz(questions);
            } catch (error) {
                document.getElementById('quizContent').innerHTML = `<p style="color: red; text-align: center;">Error loading questions: ${error.message}</p>`;
            }
        }

        // Display quiz questions with multiple choice and validation
        function displayQuiz(questions) {
            const container = document.getElementById('quizContent');
            container.innerHTML = '';
            let currentQuestionIndex = 0;

            function renderQuestion(index) {
                if (index < 0 || index >= questions.length) return;
                currentQuestionIndex = index;
                const q = questions[index];

                const questionDiv = document.createElement('div');
                questionDiv.className = 'quiz-question';

                const questionText = document.createElement('h3');
                questionText.style.marginBottom = '1rem';
                questionText.style.color = '#0066FF';
                questionText.textContent = `Q${index + 1}: ${q.question}`;

                const topicDiff = document.createElement('p');
                topicDiff.style.fontSize = '0.9rem';
                topicDiff.style.color = '#666';
                topicDiff.style.marginBottom = '1.5rem';
                topicDiff.textContent = `Topic: ${q.topic || 'N/A'} | Difficulty: ${q.difficulty || 'N/A'}/10`;

                const choicesDiv = document.createElement('div');
                choicesDiv.className = 'quiz-choices';
                choicesDiv.style.display = 'flex';
                choicesDiv.style.flexDirection = 'column';
                choicesDiv.style.gap = '0.8rem';

                const choices = q.choices || [];
                const correctIndex = q.correct_index !== undefined ? q.correct_index : 0;

                choices.forEach((choice, i) => {
                    const btn = document.createElement('button');
                    btn.className = 'choice-btn';
                    btn.textContent = `${String.fromCharCode(65 + i)}. ${choice}`;
                    btn.style.padding = '0.8rem 1rem';
                    btn.style.textAlign = 'left';
                    btn.style.backgroundColor = '#FFF9E6';
                    btn.style.color = '#000';
                    btn.style.border = '3px solid #999';
                    btn.style.borderRadius = '0.6rem';
                    btn.style.cursor = 'pointer';
                    btn.style.fontWeight = 'bold';
                    btn.style.transition = 'all 0.3s';

                    btn.onclick = () => {
                        // Disable all buttons after answer
                        document.querySelectorAll('.choice-btn').forEach(b => b.disabled = true);

                        if (i === correctIndex) {
                            // Green highlight for correct
                            btn.style.backgroundColor = '#4CAF50';
                            btn.style.color = 'white';
                            btn.style.borderColor = '#2E7D32';
                        } else {
                            // Red highlight for incorrect
                            btn.style.backgroundColor = '#FF5252';
                            btn.style.color = 'white';
                            btn.style.borderColor = '#C62828';
                        }

                        // Show correct answer if user picked wrong
                        if (i !== correctIndex) {
                            const correctBtn = choicesDiv.children[correctIndex];
                            if (correctBtn) {
                                correctBtn.style.backgroundColor = '#4CAF50';
                                correctBtn.style.color = 'white';
                                correctBtn.style.borderColor = '#2E7D32';
                            }
                        }
                    };

                    choicesDiv.appendChild(btn);
                });

                // Navigation buttons
                const navDiv = document.createElement('div');
                navDiv.style.display = 'flex';
                navDiv.style.gap = '1rem';
                navDiv.style.marginTop = '2rem';
                navDiv.style.justifyContent = 'space-between';

                if (index > 0) {
                    const prevBtn = document.createElement('button');
                    prevBtn.textContent = '← Previous';
                    prevBtn.style.flex = '1';
                    prevBtn.onclick = () => renderQuestion(index - 1);
                    navDiv.appendChild(prevBtn);
                } else {
                    navDiv.style.justifyContent = 'flex-end';
                }

                if (index < questions.length - 1) {
                    const nextBtn = document.createElement('button');
                    nextBtn.textContent = 'Next →';
                    nextBtn.style.flex = '1';
                    nextBtn.onclick = () => renderQuestion(index + 1);
                    navDiv.appendChild(nextBtn);
                }

                questionDiv.appendChild(questionText);
                questionDiv.appendChild(topicDiff);
                questionDiv.appendChild(choicesDiv);
                questionDiv.appendChild(navDiv);
                container.innerHTML = '';
                container.appendChild(questionDiv);

                // Update progress
                document.getElementById('quizProgress').textContent = `Question ${index + 1} of ${questions.length}`;
            }

            renderQuestion(0);
        }

        function extractVideoId(url) {
            const patterns = [
                /(?:youtube\.com\/watch\?v=|youtu\.be\/)([^&\n?#]+)/,
                /youtube\.com\/embed\/([^&\n?#]+)/
            ];
            
            for (let pattern of patterns) {
                const match = url.match(pattern);
                if (match) {
                    return match[1];
                }
            }
            return null;
        }

        function showMessage(message, type = 'error') {
            const errorEl = document.getElementById('errorMessage');
            const successEl = document.getElementById('successMessage');
            
            if (type === 'error') {
                errorEl.textContent = message;
                errorEl.classList.add('active');
                successEl.classList.remove('active');
            } else {
                successEl.textContent = message;
                successEl.classList.add('active');
                errorEl.classList.remove('active');
            }
        }

        function clearMessages() {
            document.getElementById('errorMessage').classList.remove('active');
            document.getElementById('successMessage').classList.remove('active');
        }

        async function loadVideo() {
            const url = document.getElementById('youtubeUrl').value.trim();
            
            if (!url) {
                showMessage('Please enter a YouTube URL');
                return;
            }

            const videoId = extractVideoId(url);
            
            if (!videoId) {
                showMessage('Invalid YouTube URL');
                return;
            }

            clearMessages();
            showMessage('Processing YouTube video...', 'success');
            
            // Load video in iframe
            const iframe = document.getElementById('youtubePlayer');
            iframe.src = `https://www.youtube.com/embed/${videoId}?enablejsapi=1`;
            
            document.getElementById('videoSection').classList.add('active');
            document.getElementById('emptyState').style.display = 'none';

            // Send to backend for processing
            try {
                const response = await fetch(`${API_BASE_URL}/api/process-youtube`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({ url })
                });
                
                const data = await response.json();
                
                if (response.ok && data.success) {
                    showMessage(data.message, 'success');
                } else {
                    showMessage(data.error || 'Failed to process video', 'error');
                }
            } catch (error) {
                showMessage(`Backend error: ${error.message}. Make sure backend is running on port 5000.`, 'error');
            }
        }

        document.getElementById('youtubeUrl').addEventListener('keypress', function(event) {
            if (event.key === 'Enter') {
                loadVideo();
            }
        });
