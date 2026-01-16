// API Configuration
const API_URL = 'http://localhost:8000';

// State
let currentBoardId = null;
let allBoards = [];
let allTasks = [];
let allProjects = [];
let currentProjectFilter = '';

// Initialize app
document.addEventListener('DOMContentLoaded', () => {
    setupTabs();
    loadBoards();
    loadProjects();
});

const PRIORITY_MAP = {
    1: 'low',
    2: 'medium',
    3: 'high'
};

const PRIORITY_TO_INT = {
    'low': 1,
    'medium': 2,
    'high': 3
};

// Funkcje pomocnicze
function priorityToString(priority) {
    return PRIORITY_MAP[priority] || 'medium';
}

function priorityToInt(priorityStr) {
    return PRIORITY_TO_INT[priorityStr] || 2;
}

// Tab Navigation
function setupTabs() {
    const tabButtons = document.querySelectorAll('.tab-btn');
    const tabContents = document.querySelectorAll('.tab-content');

    tabButtons.forEach(button => {
        button.addEventListener('click', () => {
            const tabName = button.dataset.tab;

            tabButtons.forEach(btn => btn.classList.remove('active'));
            tabContents.forEach(content => content.classList.remove('active'));

            button.classList.add('active');
            document.getElementById(`${tabName}-tab`).classList.add('active');

            if (tabName === 'tasks') {
                loadAllTasks();
            } else if (tabName === 'projects') {
                loadProjects();
            } else if (tabName === 'boards') {
                const select = document.getElementById('project-filter');
                select.value = currentProjectFilter;
                loadBoards(currentProjectFilter);
            }
        });
    });
}

// API Calls
async function apiCall(endpoint, method = 'GET', body = null) {
    const url = `${API_URL}${endpoint}`;

    const options = {
        method,
        headers: {
            'Content-Type': 'application/json',
        },
    };

    if (body) {
        options.body = JSON.stringify(body);
    }

    try {
        const response = await fetch(url, options);

        if (!response.ok) {
            const error = await response.json();
            console.error('❌ API Error Response:', error);
            throw new Error(error.detail || 'Request failed');
        }

        if (response.status === 204) {
            return { success: true };
        }

        const data = await response.json();
        return data;
    } catch (error) {
        console.error('❌ API Call failed:', error);
        throw error;
    }
}

// Load Boards
async function loadBoards(project = undefined) {
    const container = document.getElementById('boards-container');
    container.innerHTML = '<div class="loading">Loading boards...</div>';

    try {
        // jeśli nie podano parametru, użyj obecnego filtra
        const effectiveProject = (project !== undefined) ? project : currentProjectFilter || '';
        // zachowaj filtr globalnie
        currentProjectFilter = effectiveProject;

        // ustaw wartość selecta (jeśli istnieje)
        const select = document.getElementById('project-filter');
        if (select) select.value = currentProjectFilter;

        const endpoint = effectiveProject ? `/boards?project=${encodeURIComponent(effectiveProject)}` : '/boards';

        allBoards = await apiCall(endpoint);

        if (allBoards.length === 0) {
            container.innerHTML = `
                <div class="empty-state">
                    <h3>No TaskBoards yet</h3>
                    <p>Create your first TaskBoard to get started!</p>
                </div>
            `;
            return;
        }

        container.innerHTML = '';
        allBoards.forEach((board, index) => {
            const card = createBoardCardFromTemplate(board);
            container.appendChild(card);
            loadBoardStats(board._id);
        });

    } catch (error) {
        console.error('❌ Failed to load boards:', error);
        container.innerHTML = '<div class="empty-state"><h3>Failed to load boards</h3></div>';
    }
}

// Create Board Card from Template
function createBoardCardFromTemplate(board) {
    const template = document.getElementById('board-card-template');
    const clone = template.content.cloneNode(true);

    const card = clone.querySelector('.board-card');
    card.dataset.boardId = board._id;

    // Fill basic info
    clone.querySelector('.board-title').textContent = board.name;
    clone.querySelector('.board-project').textContent = board.project;

    const priorityEl = clone.querySelector('.board-priority');
    const priorityStr = priorityToString(board.priority);
    priorityEl.textContent = priorityStr.toUpperCase();
    priorityEl.classList.add(`priority-${priorityStr}`);

    const statsTextEl = clone.querySelector('.board-stats-text');
    statsTextEl.textContent = `📝 ${board.tasks ? board.tasks.length : 0} tasks`;

    if (board.is_done) {
        clone.querySelector('.board-done-badge').style.display = 'inline';
        card.classList.add('done');
    }

    // Deadline
    const deadlineEl = clone.querySelector('.board-deadline');
    if (board.deadline) {
        const deadline = new Date(board.deadline);
        const isOverdue = deadline < new Date() && !board.is_done;
        deadlineEl.textContent = deadline.toLocaleDateString();
        if (isOverdue) {
            deadlineEl.classList.add('overdue');
            // Add visual indicator to card
            card.style.borderTopColor = '#dc3545';
            card.style.borderTopWidth = '3px';
        }
    } else {
        deadlineEl.textContent = 'No deadline';
    }

    // Event listeners
    const viewButtons = clone.querySelectorAll('[data-click="view"], .btn-view');
    viewButtons.forEach(btn => {
        btn.addEventListener('click', (e) => {
            e.stopPropagation();
            showBoardDetails(board._id);
        });
    });

    clone.querySelector('.btn-delete').addEventListener('click', (e) => {
        e.stopPropagation();
        deleteBoardFromList(board._id);
    });

    return clone;
}

// Load Board Statistics
async function loadBoardStats(boardId) {
    try {
        const stats = await apiCall(`/boards/${boardId}/statistics`);
        const card = document.querySelector(`[data-board-id="${boardId}"]`);
        if (!card) return;

        // Update stats text
        card.querySelector('.board-stats-text').textContent = `📝 ${stats.done_tasks}/${stats.total_tasks}`;

        // Update progress bar
        card.querySelector('.progress-fill').style.width = `${stats.progress}%`;

        // Update time
        const dedicated = stats.total_dedicated_time_minutes || 0;
        const devoted = stats.total_devoted_time_minutes || 0;
        const timeEl = card.querySelector('.board-time');

        if (dedicated > 0) {
            const color = devoted > dedicated ? '#dc3545' : '#28a745';
            timeEl.innerHTML = `<span style="color: ${color};">${devoted}/${dedicated}min</span>`;
        } else {
            timeEl.textContent = `${devoted}min`;
        }
    } catch (error) {
        console.error(`Failed to load stats for board ${boardId}:`, error);
    }
}

// Delete Board from List
async function deleteBoardFromList(boardId) {
    if (!confirm('Delete this board and ALL its tasks? This cannot be undone!')) return;

    await apiCall(`/boards/${boardId}`, 'DELETE');
    loadBoards(currentProjectFilter);
    loadProjects();
}

// Show Board Details (simplified - using string template for now)
async function showBoardDetails(boardId) {
    currentBoardId = boardId;

    const modal = document.getElementById('boardDetailsModal');
    const content = document.getElementById('boardDetailsContent');

    content.innerHTML = '<div class="loading">Loading details...</div>';
    modal.classList.add('active');

    try {
        const board = await apiCall(`/boards/${boardId}`);

        const [stats, tasks] = await Promise.all([
            apiCall(`/boards/${boardId}/statistics`).catch(err => {
                console.warn('⚠️ Stats failed, using defaults:', err);
                return {
                    total_tasks: 0, done_tasks: 0, to_do_tasks: 0, progress: 0,
                    overdue_tasks_count: 0, days_overdue: 0,
                    total_dedicated_time_minutes: 0, total_devoted_time_minutes: 0
                };
            }),
            apiCall(`/boards/${boardId}/tasks`).catch(err => {
                console.warn('⚠️ Tasks failed, using empty array:', err);
                return [];
            })
        ]);

        // Calculate additional statistics from tasks
        const overdueTasks = tasks.filter(t =>
            t.deadline && new Date(t.deadline) < new Date() && !t.is_done
        );

        const timeExceededTasks = tasks.filter(t =>
            t.dedicated_time && t.devoted_time > t.dedicated_time && !t.is_done
        );

        const tasksWithTime = tasks.filter(t => t.dedicated_time);
        const totalDedicatedFromTasks = tasksWithTime.reduce((sum, t) => sum + (t.dedicated_time || 0), 0);
        const totalDevotedFromTasks = tasksWithTime.reduce((sum, t) => sum + (t.devoted_time || 0), 0);

        content.innerHTML = `
            <div class="board-details-header">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <h2>${board.name}</h2>
                    <button class="btn btn-sm btn-secondary" onclick="showEditBoardModal('${boardId}')" style="margin-left: auto;">
                        ⚙️ Edit Board
                    </button>
                </div>
                <div style="margin-top: 10px;">
                    <span class="board-project">${board.project}</span>
                    <span class="priority priority-${priorityToString(board.priority)}" style="margin-left: 10px;">
                        ${priorityToString(board.priority).toUpperCase()}
                </span>
                    ${board.deadline ? `<span style="margin-left: 10px;">📅 Due: ${new Date(board.deadline).toLocaleDateString()}</span>` : ''}
                </div>
            </div>

            <div class="stats-grid">
                <div class="stat-card">
                    <div class="stat-value">${stats.total_tasks}</div>
                    <div class="stat-label">Total Tasks</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value" style="color: #28a745;">${stats.done_tasks}</div>
                    <div class="stat-label">✓ Completed</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value" style="color: #667eea;">${stats.to_do_tasks}</div>
                    <div class="stat-label">📝 To Do</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value">${stats.progress}%</div>
                    <div class="stat-label">Progress</div>
                </div>
            </div>

            ${stats.overdue_tasks_count > 0 || overdueTasks.length > 0 ? `
                <div class="alert alert-danger">
                    <strong>⚠️ ${overdueTasks.length} Overdue Task(s)</strong>
                    ${stats.days_overdue > 0 ? `<br>Most overdue: <strong>${stats.days_overdue} days late</strong>` : ''}
                    ${stats.most_overdue_task ? `<br>"${stats.most_overdue_task.title}"` : ''}
                </div>
            ` : ''}

            ${timeExceededTasks.length > 0 ? `
                <div class="alert alert-warning">
                    <strong>⏱️ ${timeExceededTasks.length} Task(s) Exceeded Time Budget</strong>
                </div>
            ` : ''}

            <h3 style="margin-top: 30px; margin-bottom: 15px;">⏱️ Time Statistics</h3>
            <div class="stats-grid">
                <div class="stat-card">
                    <div class="stat-value">${stats.total_dedicated_time_minutes || 0}</div>
                    <div class="stat-label">Expected Minutes</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value" style="color: ${totalDevotedFromTasks > totalDedicatedFromTasks ? '#dc3545' : '#28a745'};">
                        ${stats.total_devoted_time_minutes || 0}
                    </div>
                    <div class="stat-label">Actual Minutes</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value" style="color: ${totalDevotedFromTasks > totalDedicatedFromTasks ? '#dc3545' : '#28a745'};">
                        ${Math.abs((stats.total_devoted_time_minutes || 0) - (stats.total_dedicated_time_minutes || 0))}
                    </div>
                    <div class="stat-label">Time Difference</div>
                </div>
            </div>

            <div style="margin: 20px 0; display: flex; gap: 10px; flex-wrap: wrap;">
                <button class="btn btn-primary" onclick="console.log('🖱️ Add Task button clicked for board:', '${boardId}'); showCreateTaskModal('${boardId}')">
                    + Add Task
                </button>
                ${!board.is_done ? `
                    <button class="btn btn-success" onclick="closeBoard('${boardId}')">
                        ✓ Mark as Done
                    </button>
                ` : `
                    <button class="btn btn-secondary" onclick="reopenBoard('${boardId}')">
                        ↻ Reopen Board
                    </button>
                `}
                <button class="btn btn-danger" onclick="deleteBoard('${boardId}')">
                    🗑️ Delete Board
                </button>
            </div>

            <div class="tasks-section">
                <h3>Tasks (${tasks.length})</h3>
                ${overdueTasks.length > 0 ? `
                    <div style="margin-bottom: 10px;">
                        <span class="badge badge-danger">🔴 ${overdueTasks.length} overdue</span>
                    </div>
                ` : ''}
                ${timeExceededTasks.length > 0 ? `
                    <div style="margin-bottom: 10px;">
                        <span class="badge badge-warning">⏱️ ${timeExceededTasks.length} over time budget</span>
                    </div>
                ` : ''}
                <div id="board-tasks-list"></div>
            </div>
        `;

        // Render tasks using template
        const tasksList = content.querySelector('#board-tasks-list');
        if (tasks.length > 0) {
            // Tasks are already sorted by backend
            tasks.forEach(task => {
                const taskEl = createTaskItemFromTemplate(task);
                tasksList.appendChild(taskEl);
            });
        } else {
            tasksList.innerHTML = '<p style="color: #999; margin-top: 15px;">No tasks yet. Add your first task!</p>';
        }

    } catch (error) {
        console.error('❌ Failed to load board details:', error);
        content.innerHTML = '<div class="empty-state"><h3>Failed to load board details</h3></div>';
    }
}

// Helper function to format overdue time
function formatOverdueTime(deadline) {
    const now = new Date();
    const deadlineDate = new Date(deadline);
    const diffMs = now - deadlineDate;

    const diffMinutes = Math.floor(diffMs / (1000 * 60));
    const diffHours = Math.floor(diffMs / (1000 * 60 * 60));
    const diffDays = Math.floor(diffMs / (1000 * 60 * 60 * 24));

    // If less than 24 hours overdue, show hours and minutes
    if (diffHours < 24) {
        const hours = diffHours;
        const minutes = diffMinutes % 60;
        if (hours === 0) {
            return `${minutes} min overdue!`;
        }
        return `${hours}h ${minutes}min overdue!`;
    }

    // If 24+ hours, show days
    return `${diffDays} days overdue!`;
}

// Create Task Item from Template
function createTaskItemFromTemplate(task) {
    const template = document.getElementById('task-item-template');
    const clone = template.content.cloneNode(true);

    const item = clone.querySelector('.task-item');
    if (task.is_done) {
        item.classList.add('done');
    }

    // Check if task is overdue
    const isOverdue = task.deadline && new Date(task.deadline) < new Date() && !task.is_done;
    if (isOverdue) {
        item.classList.add('overdue-task');
    }

    // Check if task exceeded dedicated time
    const timeExceeded = task.dedicated_time && task.devoted_time > task.dedicated_time;
    if (timeExceeded && !task.is_done) {
        item.classList.add('time-exceeded');
    }

    clone.querySelector('.task-title').textContent = task.title;

    const priorityEl = clone.querySelector('.task-priority');
    const priorityStr = priorityToString(task.priority);
    priorityEl.textContent = priorityStr.toUpperCase();
    priorityEl.classList.add(`priority-${priorityStr}`);

    const deadlineEl = clone.querySelector('.task-deadline');
    if (task.deadline) {
        const deadline = new Date(task.deadline);

        if (isOverdue) {
            const overdueText = formatOverdueTime(task.deadline);
            deadlineEl.innerHTML = `📅 <span class="overdue">${deadline.toLocaleDateString()} (${overdueText})</span>`;
        } else {
            deadlineEl.textContent = `📅 ${deadline.toLocaleDateString()}`;
        }
    } else {
        deadlineEl.textContent = '📅 No deadline';
    }

    const timeExpectedEl = clone.querySelector('.task-time-expected');
    const timeActualEl = clone.querySelector('.task-time-actual');

    if (task.dedicated_time) {
        const timePercent = task.devoted_time ? ((task.devoted_time / task.dedicated_time) * 100).toFixed(0) : 0;
        const timeColor = task.devoted_time > task.dedicated_time ? '#dc3545' : '#28a745';

        timeExpectedEl.textContent = `⏱️ ${task.dedicated_time}min (expected)`;
        timeActualEl.innerHTML = `✓ <span style="color: ${timeColor}; font-weight: bold;">${task.devoted_time || 0}min (${timePercent}%)</span>`;
    } else {
        timeExpectedEl.remove();
        timeActualEl.textContent = `✓ ${task.devoted_time || 0}min (actual)`;
    }

    // Buttons
    const editBtn = clone.querySelector('.btn-edit');
    editBtn.addEventListener('click', (e) => {
        e.stopPropagation();
        showEditTaskModal(task._id);
    });

    const doneBtn = clone.querySelector('.btn-done');
    const reopenBtn = clone.querySelector('.btn-reopen');

    if (task.is_done) {
        doneBtn.style.display = 'none';
        reopenBtn.style.display = 'inline-block';
        reopenBtn.addEventListener('click', (e) => {
            e.stopPropagation();
            reopenTask(task._id);
        });
    } else {
        doneBtn.addEventListener('click', (e) => {
            e.stopPropagation();
            closeTask(task._id);
        });
    }

    clone.querySelector('.btn-delete-task').addEventListener('click', (e) => {
        e.stopPropagation();
        deleteTask(task._id);
    });

    return clone;
}

// Load All Tasks
async function loadAllTasks() {
    const container = document.getElementById('tasks-container');
    container.innerHTML = '<div class="loading">Loading tasks...</div>';

    try {
        // Tasks are already sorted by backend (is_done ASC, priority DESC)
        allTasks = await apiCall('/tasks');

        if (allTasks.length === 0) {
            container.innerHTML = `
                <div class="empty-state">
                    <h3>No tasks yet</h3>
                    <p>Create a TaskBoard and add tasks to get started!</p>
                </div>
            `;
            return;
        }

        container.innerHTML = '';
        allTasks.forEach(task => {
            const taskEl = createTaskItemFromTemplate(task);
            container.appendChild(taskEl);
        });
    } catch (error) {
        container.innerHTML = '<div class="empty-state"><h3>Failed to load tasks</h3></div>';
    }
}

// Load Projects
async function loadProjects() {
    try {
        allProjects = await apiCall('/boards/projects');

        const filter = document.getElementById('project-filter');
        filter.innerHTML = '<option value="">All Projects</option>' +
            allProjects.map(p => `<option value="${p}">${p}</option>`).join('');
        filter.value = currentProjectFilter;
        const container = document.getElementById('projects-container');

        if (allProjects.length === 0) {
            container.innerHTML = '<div class="empty-state"><h3>No projects yet</h3></div>';
            return;
        }

        const allBoardsForStats = await apiCall('/boards');

        const projectStats = {};
        allBoardsForStats.forEach(board => {
            if (!projectStats[board.project]) {
                projectStats[board.project] = { boards: 0, tasks: 0, done: 0 };
            }
            projectStats[board.project].boards++;
            projectStats[board.project].tasks += board.tasks ? board.tasks.length : 0;
            if (board.is_done) projectStats[board.project].done++;
        });

        container.innerHTML = '';
        allProjects.forEach(project => {
            const stats = projectStats[project] || { boards: 0, tasks: 0, done: 0 };
            const projectEl = createProjectCardFromTemplate(project, stats);
            container.appendChild(projectEl);
        });
    } catch (error) {
        console.error('Failed to load projects:', error);
    }
}

// Create Project Card from Template
function createProjectCardFromTemplate(project, stats) {
    const template = document.getElementById('project-card-template');
    const clone = template.content.cloneNode(true);

    clone.querySelector('.project-name').textContent = project;
    clone.querySelector('.project-boards-count').textContent = stats.boards;
    clone.querySelector('.project-done-count').textContent = stats.done;
    clone.querySelector('.project-tasks-count').textContent = stats.tasks;

    clone.querySelector('.btn-view-project').addEventListener('click', () => {
        filterByProject(project);
    });

    return clone;
}

// Filter
function filterBoards() {
    const select = document.getElementById('project-filter');
    currentProjectFilter = select.value;
    loadBoards(select.value);
}

function filterByProject(project) {
    currentProjectFilter = project;
    document.querySelector('[data-tab="boards"]').click();
    document.getElementById('project-filter').value = project;
    loadBoards(project);
}

// Modal Functions
function showCreateBoardModal() {
    document.getElementById('createBoardModal').classList.add('active');
}

function showCreateTaskModal(boardId) {
    currentBoardId = boardId;
    document.getElementById('taskBoardId').value = boardId;

    document.getElementById('createTaskModal').classList.add('active');
}

async function showEditTaskModal(taskId) {
    if (!taskId || taskId === 'undefined') {
        console.error('❌ Invalid taskId passed to showEditTaskModal:', taskId);
        return;
    }

    try {
        const task = await apiCall(`/tasks/${taskId}`);

        // Set the hidden input
        const editTaskIdInput = document.getElementById('editTaskId');
        editTaskIdInput.value = task._id;

        // Set other fields
        document.getElementById('editTaskTitle').value = task.title;
        document.getElementById('editTaskPriority').value = priorityToString(task.priority);
        document.getElementById('editTaskDeadline').value = task.deadline ?
            new Date(task.deadline).toISOString().slice(0, 16) : '';
        document.getElementById('editTaskDedicatedTime').value = task.dedicated_time || '';
        document.getElementById('editTaskDevotedTime').value = task.devoted_time || 0;

        document.getElementById('editTaskModal').classList.add('active');
    } catch (error) {
        console.error('❌ Failed to load task:', error);
    }
}

async function showEditBoardModal(boardId) {
    if (!boardId || boardId === 'undefined') {
        console.error('❌ Invalid boardId passed to showEditBoardModal:', boardId);
        return;
    }

    try {
        const board = await apiCall(`/boards/${boardId}`);

        // Set the hidden input
        document.getElementById('editBoardId').value = board._id;

        // Set other fields
        document.getElementById('editBoardName').value = board.name;
        document.getElementById('editBoardProject').value = board.project;
        document.getElementById('editBoardPriority').value = priorityToString(board.priority);
        document.getElementById('editBoardDeadline').value = board.deadline ?
            new Date(board.deadline).toISOString().slice(0, 16) : '';

        document.getElementById('editBoardModal').classList.add('active');
    } catch (error) {
        console.error('❌ Failed to load board:', error);
    }
}

function closeModal(modalId) {
    const modal = document.getElementById(modalId);
    modal.classList.remove('active');

    // Reset forms
    if (modalId === 'createBoardModal') {
        document.getElementById('createBoardForm').reset();
    } else if (modalId === 'createTaskModal') {
        document.getElementById('createTaskForm').reset();
    } else if (modalId === 'editTaskModal') {
        document.getElementById('editTaskForm').reset();
    }
}

// CRUD - Boards
async function createBoard(event) {
    event.preventDefault();

    const projectValue = document.getElementById('boardProject').value.trim();
    const data = {
        name: document.getElementById('boardName').value,
        project: projectValue || undefined,
        priority: priorityToInt(document.getElementById('boardPriority').value),
        deadline: document.getElementById('boardDeadline').value || null
    };

    await apiCall('/boards/', 'POST', data);
    closeModal('createBoardModal');
    loadBoards(currentProjectFilter);
    loadProjects();
}

async function updateBoard(event) {
    event.preventDefault();

    const boardId = document.getElementById('editBoardId').value;

    if (!boardId || boardId === 'undefined') {
        console.error('❌ Board ID is missing or undefined!');
        return;
    }

    const updates = {
        name: document.getElementById('editBoardName').value,
        project: document.getElementById('editBoardProject').value,
        priority: priorityToInt(document.getElementById('boardPriority').value),
        deadline: document.getElementById('editBoardDeadline').value || null
    };

    await apiCall(`/boards/${boardId}`, 'PUT', updates);

    // Close modal
    closeModal('editBoardModal');

    // Reload boards list and projects
    loadBoards(currentProjectFilter);
    loadProjects();

    // Show updated board details if it was open
    if (currentBoardId === boardId) {
        showBoardDetails(boardId);
    }
}

// CRUD - Tasks
async function createTask(event) {
    event.preventDefault();

    const boardId = document.getElementById('taskBoardId').value;
    const data = {
        title: document.getElementById('taskTitle').value,
        priority: priorityToInt(document.getElementById('taskPriority').value),
        deadline: document.getElementById('taskDeadline').value || null,
        dedicated_time: document.getElementById('taskDedicatedTime').value || null,
        board_id: boardId
    };

    await apiCall('/tasks', 'POST', data);
    closeModal('createTaskModal');
    showBoardDetails(boardId);
}

async function updateTask(event) {
    event.preventDefault();

    const taskId = document.getElementById('editTaskId').value;

    const updates = {
        title: document.getElementById('editTaskTitle').value,
        priority: priorityToInt(document.getElementById('editTaskPriority').value),
        deadline: document.getElementById('editTaskDeadline').value || null,
        dedicated_time: document.getElementById('editTaskDedicatedTime').value || null,
        devoted_time: document.getElementById('editTaskDevotedTime').value || 0
    };

    await apiCall(`/tasks/${taskId}`, 'PUT', updates);
    closeModal('editTaskModal');

    // Sprawdza aktywną zakładkę
    const activeTab = document.querySelector('.tab-content.active');

    if (activeTab && activeTab.id === 'tasks-tab') {
        // Użytkownik był w zakładce All Tasks - przeładuj listę tasków
        loadAllTasks();
    } else if (currentBoardId) {
        // Użytkownik był w szczegółach boarda - przeładuj board
        showBoardDetails(currentBoardId);
    }
}

// Close Board (mark as done)
async function closeBoard(boardId) {
    await apiCall(`/boards/${boardId}/close`, 'POST');
    loadBoards(currentProjectFilter);
    loadProjects();
}

// Reopen Board
async function reopenBoard(boardId) {
    await apiCall(`/boards/${boardId}/reopen`, 'POST');
    loadBoards(currentProjectFilter);
    loadProjects();
}

// Close Task (mark as done)
async function closeTask(taskId) {
    await apiCall(`/tasks/${taskId}/close`, 'POST');
    showBoardDetails(currentBoardId);
}

// Reopen Task
async function reopenTask(taskId) {
    await apiCall(`/tasks/${taskId}/reopen`, 'POST');
    showBoardDetails(currentBoardId);
}

// Delete Task
async function deleteTask(taskId) {
    await apiCall(`/tasks/${taskId}`, 'DELETE');
    showBoardDetails(currentBoardId);
}